import json
import boto3
from botocore.config import Config
import os
from dotenv import load_dotenv

load_dotenv()

class BedrockClient:
    def __init__(self):
        """Initialize Bedrock client with AWS credentials"""
        self.region = os.getenv('AWS_REGION', 'us-east-1')
        self.model_id = os.getenv('BEDROCK_MODEL_ID', 'anthropic.claude-3-sonnet-20240229-v1:0')

        # Configure boto3 client with retry settings
        config = Config(
            region_name=self.region,
            retries={'max_attempts': 3, 'mode': 'adaptive'}
        )

        self.client = boto3.client(
            service_name='bedrock-runtime',
            config=config
        )

    def generate_response(self, messages):
        """
        Generate response from Bedrock using conversation history

        Args:
            messages: List of message dictionaries with 'role' and 'content'
                     Format: [{"role": "user", "content": "..."}, ...]

        Returns:
            str: Generated response from the model
        """
        try:
            # Prepare the request body for Claude
            body = json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 4096,
                "messages": messages,
                "temperature": 0.7,
            })

            # Call Bedrock API
            response = self.client.invoke_model(
                modelId=self.model_id,
                body=body
            )

            # Parse the response
            response_body = json.loads(response['body'].read())

            # Extract the assistant's message
            assistant_message = response_body['content'][0]['text']

            return assistant_message

        except Exception as e:
            print(f"Error calling Bedrock: {str(e)}")
            raise Exception(f"Failed to generate response: {str(e)}")
