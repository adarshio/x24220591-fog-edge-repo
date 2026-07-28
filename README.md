Fitness Monitoring System - Fog & Edge Computing
Real-time fitness monitoring system using AWS Fog & Edge computing architecture for continuous health tracking and alert generation.

Prerequisites
AWS Account with appropriate permissions

Python 3.9+

Git

AWS CLI configured

GitHub account (for CI/CD)

AWS Services Used
AWS IoT Core | AWS Lambda | Amazon SQS | Amazon SNS | Amazon DynamoDB | Amazon API Gateway | AWS Cloud9 | AWS Elastic Beanstalk | GitHub Actions

Sensors Monitored
Heart Rate (BPM) | Gyroscope (Roll/Pitch/Yaw) | Blood Pressure (Systolic/Diastolic) | SPO2 (Oxygen Saturation) | Body Temperature | Heart Rate Variability (HRV)

Setup Instructions
1. Clone Repository
Clone the project to your local machine or AWS Cloud9.

2. AWS IoT Core
Create Thing: fog_thing

Download certificates (Root CA, Device Cert, Private Key)

Place certificates in project root

Create MQTT topic: fitness/client

3. IoT Rule
Create rule to route messages from fitness/client topic to SQS

Rule query: SELECT * FROM 'fitness/client'

Add CloudWatch Logs for monitoring

4. SQS Queue
Create Standard queue: sqs_fog_edge

Set as target for IoT Rule

Default visibility timeout: 30 seconds

Message retention: 4 days

5. DynamoDB Table
Table: dynamodb_fog_edge

Partition Key: user_id (String)

Sort Key: record_id (String - UUID)

Billing Mode: PAY_PER_REQUEST

Create GSI: timestamp-index for time-based queries

6. SNS Topic
Topic: fog_sns

Subscribe email endpoint for alerts

Confirm subscription via email

Configure message attributes for alert type

7. Lambda Function
Function: lambda_fog

Runtime: Python 3.9

IAM Roles: DynamoDB, SNS, SQS, CloudWatch Logs

Trigger: SQS (batch size: 10)

Deploy: lambda_function.py

8. API Gateway
REST API with resource /

Method: GET

Integration: Lambda Proxy to lambda_fog

Enable CORS

Deploy to stage (e.g., default)

9. Flask Dashboard
Update API_URL in application.py

Update SNS_TOPIC_ARN in application.py

Deploy to Elastic Beanstalk

Access via: http://fitness-fog.us-east-1.elasticbeanstalk.com/

10. Sensor Simulator
Update certificate paths in sensor_data.py

Configure AWS IoT Core endpoint

Set USER_ID (default: FIT-001)

Run simulator: python sensor_data.py

11. CI/CD Pipeline
Create GitHub repository

Set Secrets: AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_DEFAULT_REGION

Push code to trigger automatic deployment to Elastic Beanstalk

Adarsh Sharma
X24220591