import boto3
import csv
from io import StringIO
import openai
import os

s3 = boto3.client('s3')
openai.api_key = os.getenv('OPENAI_API_KEY')

def read_account_ids(bucket, key):
    obj = s3.get_object(Bucket=bucket, Key=key)
    csv_data = obj['Body'].read().decode('utf-8')
    reader = csv.DictReader(StringIO(csv_data))
    return {row['account_id'] for row in reader}

def generate_summary(added, removed):
    prompt = f"""
    You are an assistant analyzing account ID changes.

    - New accounts this month: {list(added)}
    - Removed accounts since last month: {list(removed)}

    Please summarize the key differences in simple English.
    """

    response = openai.ChatCompletion.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=300
    )

    return response['choices'][0]['message']['content']

def lambda_handler(event, context):
    bucket = 'test-months'  # Replace with your bucket name
    current_key = 'MONTH1 - Sheet1.csv'
    past_key = 'MONTH2 - Sheet1.csv'

    current_ids = read_account_ids(bucket, current_key)
    past_ids = read_account_ids(bucket, past_key)

    added = current_ids - past_ids
    removed = past_ids - current_ids

    summary = generate_summary(added, removed)
    
    print("=== Summary ===")
    print(summary)

    return {
        'statusCode': 200,
        'body': summary
    }
