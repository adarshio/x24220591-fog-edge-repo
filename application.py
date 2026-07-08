# # app.py
# from flask import Flask, render_template, jsonify, request
# from flask_cors import CORS
# import requests
# from datetime import datetime, timedelta
# import json
# import logging
# import threading
# import time
# from collections import defaultdict

# application = Flask(__name__)
# app = application
# CORS(app)

# # Configure logging
# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

# # API Gateway endpoint for your Lambda
# API_URL = "https://h3w2q8l3qk.execute-api.us-east-1.amazonaws.com/default/lambda_fog_x24220591"

# # Global cache for real-time data
# cached_data = []
# last_fetch_time = None
# fetch_lock = threading.Lock()
# fetch_error_count = 0

# def parse_timestamp(timestamp_str):
#     """Parse timestamp that may have UUID appended"""
#     if not timestamp_str:
#         return None
    
#     try:
#         # Remove UUID suffix if present (format: timestamp_uuid)
#         if '_' in timestamp_str:
#             clean_timestamp = timestamp_str.split('_')[0]
#         else:
#             clean_timestamp = timestamp_str
        
#         # Handle Zulu timezone
#         if 'Z' in clean_timestamp:
#             clean_timestamp = clean_timestamp.replace('Z', '+00:00')
        
#         return datetime.fromisoformat(clean_timestamp)
#     except Exception as e:
#         logger.warning(f"Failed to parse timestamp '{timestamp_str}': {e}")
#         return None

# def format_timestamp_for_display(timestamp_str):
#     """Format timestamp for display in the dashboard"""
#     dt = parse_timestamp(timestamp_str)
#     if dt:
#         return dt.strftime('%H:%M:%S')
#     return timestamp_str if timestamp_str else 'Invalid Date'

# def normalize_fitness_data(data):
#     """Normalize fitness data from multiple sensors into consolidated readings"""
#     if not data:
#         return []
    
#     grouped_by_time = defaultdict(dict)
    
#     for record in data:
#         try:
#             raw_timestamp = record.get('timestamp', '')
#             parsed_dt = parse_timestamp(raw_timestamp)
            
#             if parsed_dt:
#                 group_key = parsed_dt.strftime('%Y-%m-%d %H:%M:%S')
#             else:
#                 group_key = raw_timestamp.split('_')[0] if raw_timestamp else str(len(grouped_by_time))
            
#             user_id = record.get('user_id', 'Unknown')
            
#             if not grouped_by_time[group_key]:
#                 grouped_by_time[group_key]['timestamp'] = raw_timestamp
#                 grouped_by_time[group_key]['display_timestamp'] = format_timestamp_for_display(raw_timestamp)
#                 grouped_by_time[group_key]['user_id'] = user_id
#                 grouped_by_time[group_key]['alerts'] = []
#                 grouped_by_time[group_key]['alert_count'] = 0
            
#             # Merge sensor data
#             if 'heart_rate' in record:
#                 grouped_by_time[group_key]['heart_rate'] = record.get('heart_rate', {})
#             if 'gyroscope' in record:
#                 grouped_by_time[group_key]['gyroscope'] = record.get('gyroscope', {})
#             if 'blood_pressure' in record:
#                 grouped_by_time[group_key]['blood_pressure'] = record.get('blood_pressure', {})
#             if 'spo2' in record:
#                 grouped_by_time[group_key]['spo2'] = record.get('spo2', {})
#             if 'body_temperature' in record:
#                 grouped_by_time[group_key]['body_temperature'] = record.get('body_temperature', {})
#             if 'hrv' in record:
#                 grouped_by_time[group_key]['hrv'] = record.get('hrv', {})
#             if 'workout_zone' in record:
#                 grouped_by_time[group_key]['workout_zone'] = record.get('workout_zone', {})
#             if 'activity_type' in record:
#                 grouped_by_time[group_key]['activity_type'] = record.get('activity_type', 'Unknown')
#             if 'calories_burned' in record:
#                 grouped_by_time[group_key]['calories_burned'] = record.get('calories_burned', {})
            
#             # Collect alerts
#             if record.get('alerts'):
#                 grouped_by_time[group_key]['alerts'].extend(record.get('alerts', []))
            
#         except Exception as e:
#             logger.warning(f"Error normalizing record: {e}")
#             continue
    
#     # Convert to list and clean up
#     normalized_data = []
#     for time_key, reading in grouped_by_time.items():
#         if reading.get('alerts'):
#             reading['alerts'] = list(set(reading['alerts']))
#             reading['alert_count'] = len(reading['alerts'])
#         else:
#             reading['alerts'] = []
#             reading['alert_count'] = 0
        
#         # Set defaults for missing values
#         reading.setdefault('heart_rate', {'bpm': None, 'zone': 'Unknown'})
#         reading.setdefault('gyroscope', {'roll': 0, 'pitch': 0, 'yaw': 0, 'activity': 'Unknown'})
#         reading.setdefault('blood_pressure', {'systolic': None, 'diastolic': None})
#         reading.setdefault('spo2', {'percentage': None})
#         reading.setdefault('body_temperature', {'celsius': None})
#         reading.setdefault('hrv', {'ms': None, 'status': 'Unknown'})
#         reading.setdefault('workout_zone', {'name': 'Unknown'})
#         reading.setdefault('calories_burned', {'calories': 0})
        
#         normalized_data.append(reading)
    
#     # Sort by timestamp (newest first)
#     normalized_data.sort(key=lambda x: parse_timestamp(x.get('timestamp', '')), reverse=True)
    
#     return normalized_data

# def fetch_fitness_data():
#     """Fetch fitness data from Lambda via API Gateway"""
#     global cached_data, last_fetch_time, fetch_error_count
    
#     try:
#         logger.info(f"📊 Fetching fitness data from API: {API_URL}")
#         response = requests.get(API_URL, timeout=10)
        
#         if response.status_code == 200:
#             data = response.json()
#             fetch_error_count = 0
            
#             # Handle different response formats
#             if isinstance(data, dict):
#                 if 'body' in data:
#                     try:
#                         body_data = json.loads(data['body']) if isinstance(data['body'], str) else data['body']
#                         if isinstance(body_data, dict) and 'Items' in body_data:
#                             data = body_data['Items']
#                         elif isinstance(body_data, list):
#                             data = body_data
#                         else:
#                             data = body_data.get('items', body_data.get('data', []))
#                     except:
#                         data = []
#                 elif 'Items' in data:
#                     data = data['Items']
#                 elif 'items' in data:
#                     data = data['items']
#                 elif 'data' in data:
#                     data = data['data']
#                 else:
#                     if isinstance(data, dict) and data:
#                         data = [data]
            
#             if not isinstance(data, list):
#                 data = []
            
#             # Normalize the fitness data
#             data = normalize_fitness_data(data)
            
#             # Update cache
#             with fetch_lock:
#                 cached_data = data
#                 last_fetch_time = datetime.now()
            
#             logger.info(f"✅ Successfully fetched {len(data)} fitness records")
#             return data
#         else:
#             fetch_error_count += 1
#             logger.error(f"❌ API returned status {response.status_code} (error #{fetch_error_count})")
            
#             with fetch_lock:
#                 if cached_data:
#                     return cached_data
#             return []
            
#     except requests.exceptions.RequestException as e:
#         fetch_error_count += 1
#         logger.error(f"❌ API request failed: {str(e)} (error #{fetch_error_count})")
        
#         with fetch_lock:
#             if cached_data:
#                 return cached_data
        
#         return []

# def background_fetcher():
#     """Background thread to fetch data every 2 seconds"""
#     logger.info("🔄 Background fetcher thread started - fetching data every 2 seconds")
#     while True:
#         try:
#             fetch_fitness_data()
#         except Exception as e:
#             logger.error(f"❌ Background fetcher error: {e}")
#         time.sleep(2)

# # Start background thread
# fetcher_thread = threading.Thread(target=background_fetcher, daemon=True)
# fetcher_thread.start()
# logger.info("✅ Real-time data fetcher initialized")

# @app.route('/')
# def dashboard():
#     """Render the fitness dashboard"""
#     return render_template('fitness_dashboard.html')

# @app.route('/api/health')
# def health_check():
#     """Health check endpoint"""
#     with fetch_lock:
#         return jsonify({
#             'status': 'ok',
#             'data_count': len(cached_data),
#             'last_update': last_fetch_time.isoformat() if last_fetch_time else None,
#             'api_url': API_URL,
#             'error_count': fetch_error_count
#         })

# @app.route('/api/data')
# def get_data():
#     """API endpoint to get filtered fitness data"""
#     try:
#         start_date = request.args.get('start_date')
#         end_date = request.args.get('end_date')
#         user_id = request.args.get('user_id')
        
#         with fetch_lock:
#             data = cached_data.copy() if cached_data else []
        
#         if not data:
#             return jsonify([])
        
#         # Apply date filters
#         if start_date or end_date:
#             filtered = []
#             start = datetime.fromisoformat(start_date) if start_date else None
#             end = datetime.fromisoformat(end_date) if end_date else None
            
#             for record in data:
#                 try:
#                     record_date = parse_timestamp(record.get('timestamp', ''))
#                     if record_date:
#                         if start and record_date < start:
#                             continue
#                         if end and record_date > end:
#                             continue
#                         filtered.append(record)
#                 except Exception as e:
#                     continue
#             data = filtered
        
#         # Apply user filter
#         if user_id and user_id != 'all':
#             data = [d for d in data if d.get('user_id') == user_id]
        
#         # Add display timestamp
#         for record in data:
#             if 'display_timestamp' not in record:
#                 record['display_timestamp'] = format_timestamp_for_display(record.get('timestamp', ''))
        
#         return jsonify(data)
    
#     except Exception as e:
#         logger.error(f"Error in get_data: {str(e)}")
#         return jsonify({'error': str(e)}), 500

# @app.route('/api/latest')
# def get_latest():
#     """Get latest reading for each user"""
#     try:
#         with fetch_lock:
#             if cached_data:
#                 latest_by_user = {}
#                 for record in cached_data:
#                     user_id = record.get('user_id')
#                     if user_id and user_id not in latest_by_user:
#                         record_copy = record.copy()
#                         record_copy['display_timestamp'] = format_timestamp_for_display(record.get('timestamp', ''))
#                         latest_by_user[user_id] = record_copy
#                 return jsonify(list(latest_by_user.values()))
#             return jsonify([])
#     except Exception as e:
#         logger.error(f"Error in get_latest: {str(e)}")
#         return jsonify({'error': str(e)}), 500

# @app.route('/api/users')
# def get_users():
#     """Get list of unique user IDs"""
#     try:
#         with fetch_lock:
#             if cached_data:
#                 users = list(set(d.get('user_id') for d in cached_data if d.get('user_id')))
#                 return jsonify(users)
#             return jsonify([])
#     except Exception as e:
#         logger.error(f"Error in get_users: {str(e)}")
#         return jsonify({'error': str(e)}), 500

# @app.route('/api/stats')
# def get_stats():
#     """Get statistics for the dashboard"""
#     try:
#         with fetch_lock:
#             data = cached_data if cached_data else []
        
#         if not data:
#             return jsonify({
#                 'total_readings': 0,
#                 'alert_count': 0,
#                 'users': 0,
#                 'latest': {}
#             })
        
#         total_readings = len(data)
#         alert_count = sum(1 for d in data if d.get('alert_count', 0) > 0)
#         unique_users = len(set(d.get('user_id') for d in data if d.get('user_id')))
#         latest = data[0] if data else {}
        
#         # Calculate averages from last 20 readings
#         recent = data[:min(20, len(data))]
#         heart_rates = [d.get('heart_rate', {}).get('bpm', 0) for d in recent if d.get('heart_rate', {}).get('bpm')]
#         spo2_values = [d.get('spo2', {}).get('percentage', 0) for d in recent if d.get('spo2', {}).get('percentage')]
#         temps = [d.get('body_temperature', {}).get('celsius', 0) for d in recent if d.get('body_temperature', {}).get('celsius')]
        
#         avg_hr = sum(heart_rates) / len(heart_rates) if heart_rates else 0
#         avg_spo2 = sum(spo2_values) / len(spo2_values) if spo2_values else 0
#         avg_temp = sum(temps) / len(temps) if temps else 0
        
#         return jsonify({
#             'total_readings': total_readings,
#             'alert_count': alert_count,
#             'alert_percentage': round((alert_count / total_readings) * 100, 2) if total_readings > 0 else 0,
#             'unique_users': unique_users,
#             'averages': {
#                 'heart_rate': round(avg_hr, 1),
#                 'spo2': round(avg_spo2, 1),
#                 'temperature': round(avg_temp, 1)
#             },
#             'latest': {
#                 'user_id': latest.get('user_id'),
#                 'activity': latest.get('activity_type', 'Unknown'),
#                 'heart_rate': latest.get('heart_rate', {}).get('bpm'),
#                 'spo2': latest.get('spo2', {}).get('percentage'),
#                 'temperature': latest.get('body_temperature', {}).get('celsius'),
#                 'blood_pressure_systolic': latest.get('blood_pressure', {}).get('systolic'),
#                 'blood_pressure_diastolic': latest.get('blood_pressure', {}).get('diastolic'),
#                 'zone': latest.get('workout_zone', {}).get('name', 'Unknown'),
#                 'calories': latest.get('calories_burned', {}).get('calories', 0),
#                 'alerts': latest.get('alerts', [])
#             }
#         })
#     except Exception as e:
#         logger.error(f"Error in get_stats: {str(e)}")
#         return jsonify({'error': str(e)}), 500

# @app.route('/api/alerts')
# def get_alerts():
#     """Get only alert records"""
#     try:
#         with fetch_lock:
#             data = cached_data if cached_data else []
        
#         alerts = [d for d in data if d.get('alert_count', 0) > 0]
#         for alert in alerts:
#             alert['display_timestamp'] = format_timestamp_for_display(alert.get('timestamp', ''))
#         return jsonify(alerts[:50])
#     except Exception as e:
#         logger.error(f"Error in get_alerts: {str(e)}")
#         return jsonify({'error': str(e)}), 500

# @app.route('/api/debug')
# def debug():
#     """Debug endpoint to check API status"""
#     with fetch_lock:
#         sample = []
#         for item in cached_data[:3]:
#             sample.append({
#                 'raw_timestamp': item.get('timestamp'),
#                 'display_timestamp': format_timestamp_for_display(item.get('timestamp', '')),
#                 'user_id': item.get('user_id'),
#                 'heart_rate': item.get('heart_rate', {}).get('bpm'),
#                 'activity': item.get('activity_type'),
#                 'alerts': item.get('alerts', [])
#             })
        
#         return jsonify({
#             'cached_data_count': len(cached_data),
#             'last_fetch_time': last_fetch_time.isoformat() if last_fetch_time else None,
#             'api_url': API_URL,
#             'error_count': fetch_error_count,
#             'sample_data': sample
#         })

# if __name__ == '__main__':
#     print("\n" + "="*60)
#     print("🏋️ FITNESS MONITORING DASHBOARD SERVER")
#     print("="*60)
#     print(f" API Endpoint: {API_URL}")
#     print(f" Update Interval: 2 seconds")
#     print(f" Dashboard URL: http://localhost:5000")
#     print("="*60 + "\n")
    
#     app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)







# application.py - Updated for new key structure
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import requests
from datetime import datetime, timedelta
import json
import logging
import threading
import time
from collections import defaultdict
import boto3

application = Flask(__name__)
app = application
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# API Gateway endpoint for your Lambda
API_URL = "https://h3w2q8l3qk.execute-api.us-east-1.amazonaws.com/default/lambda_fog_x24220591"

# SNS Configuration
SNS_TOPIC_ARN = "arn:aws:sns:us-east-1:014596305121:fog_sns_x24220591"
sns_client = boto3.client('sns', region_name='us-east-1')

# Global cache for real-time data
cached_data = []
last_fetch_time = None
fetch_lock = threading.Lock()
fetch_error_count = 0
sns_alert_history = []
MAX_ALERT_HISTORY = 100

# Track unique record counts
record_counts = defaultdict(int)

def send_sns_alert_from_dashboard(alert_data):
    """Send SNS notification from dashboard"""
    try:
        message = f"""
DASHBOARD ALERT - MANUAL NOTIFICATION

User ID: {alert_data.get('user_id', 'Unknown')}
Time: {datetime.utcnow().isoformat()}
Alert Type: {alert_data.get('alert_type', 'General')}

Details:
{json.dumps(alert_data, indent=2)}

This alert was triggered from the fitness monitoring dashboard.
"""
        
        response = sns_client.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject=f"DASHBOARD ALERT - {alert_data.get('user_id', 'Unknown')}",
            Message=message,
            MessageAttributes={
                'alert_type': {
                    'DataType': 'String',
                    'StringValue': alert_data.get('alert_type', 'General')
                },
                'user_id': {
                    'DataType': 'String',
                    'StringValue': alert_data.get('user_id', 'Unknown')
                },
                'source': {
                    'DataType': 'String',
                    'StringValue': 'dashboard'
                }
            }
        )
        
        logger.info(f"SNS alert sent from dashboard: {response['MessageId']}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to send SNS alert: {str(e)}")
        return False

def parse_timestamp(timestamp_str):
    """Parse timestamp that may have UUID appended"""
    if not timestamp_str:
        return None
    
    try:
        # Remove UUID suffix if present (format: timestamp_uuid)
        if '_' in timestamp_str:
            clean_timestamp = timestamp_str.split('_')[0]
        else:
            clean_timestamp = timestamp_str
        
        # Handle Zulu timezone
        if 'Z' in clean_timestamp:
            clean_timestamp = clean_timestamp.replace('Z', '+00:00')
        
        return datetime.fromisoformat(clean_timestamp)
    except Exception as e:
        logger.warning(f"Failed to parse timestamp '{timestamp_str}': {e}")
        return None

def format_timestamp_for_display(timestamp_str):
    """Format timestamp for display in the dashboard"""
    dt = parse_timestamp(timestamp_str)
    if dt:
        return dt.strftime('%H:%M:%S')
    return timestamp_str if timestamp_str else 'Invalid Date'

def normalize_fitness_data(data):
    """Normalize fitness data from multiple sensors into consolidated readings"""
    if not data:
        return []
    
    grouped_by_time = defaultdict(dict)
    
    for record in data:
        try:
            raw_timestamp = record.get('timestamp', '')
            parsed_dt = parse_timestamp(raw_timestamp)
            
            if parsed_dt:
                group_key = parsed_dt.strftime('%Y-%m-%d %H:%M:%S')
            else:
                group_key = raw_timestamp.split('_')[0] if raw_timestamp else str(len(grouped_by_time))
            
            user_id = record.get('user_id', 'Unknown')
            record_id = record.get('record_id', 'unknown')
            
            if not grouped_by_time[group_key]:
                grouped_by_time[group_key]['timestamp'] = raw_timestamp
                grouped_by_time[group_key]['display_timestamp'] = format_timestamp_for_display(raw_timestamp)
                grouped_by_time[group_key]['user_id'] = user_id
                grouped_by_time[group_key]['record_id'] = record_id
                grouped_by_time[group_key]['alerts'] = []
                grouped_by_time[group_key]['alert_count'] = 0
                grouped_by_time[group_key]['validation_status'] = record.get('validation_status', 'UNKNOWN')
                grouped_by_time[group_key]['validation_errors'] = record.get('validation_errors', [])
                grouped_by_time[group_key]['validation_warnings'] = record.get('validation_warnings', [])
            
            # Merge sensor data
            if 'heart_rate' in record:
                grouped_by_time[group_key]['heart_rate'] = record.get('heart_rate', {})
            if 'gyroscope' in record:
                grouped_by_time[group_key]['gyroscope'] = record.get('gyroscope', {})
            if 'blood_pressure' in record:
                grouped_by_time[group_key]['blood_pressure'] = record.get('blood_pressure', {})
            if 'spo2' in record:
                grouped_by_time[group_key]['spo2'] = record.get('spo2', {})
            if 'body_temperature' in record:
                grouped_by_time[group_key]['body_temperature'] = record.get('body_temperature', {})
            if 'hrv' in record:
                grouped_by_time[group_key]['hrv'] = record.get('hrv', {})
            if 'workout_zone' in record:
                grouped_by_time[group_key]['workout_zone'] = record.get('workout_zone', {})
            if 'activity_type' in record:
                grouped_by_time[group_key]['activity_type'] = record.get('activity_type', 'Unknown')
            if 'calories_burned' in record:
                grouped_by_time[group_key]['calories_burned'] = record.get('calories_burned', {})
            
            # Collect alerts
            if record.get('alerts'):
                grouped_by_time[group_key]['alerts'].extend(record.get('alerts', []))
            
        except Exception as e:
            logger.warning(f"Error normalizing record: {e}")
            continue
    
    # Convert to list and clean up
    normalized_data = []
    for time_key, reading in grouped_by_time.items():
        if reading.get('alerts'):
            reading['alerts'] = list(set(reading['alerts']))
            reading['alert_count'] = len(reading['alerts'])
        else:
            reading['alerts'] = []
            reading['alert_count'] = 0
        
        # Set defaults for missing values
        reading.setdefault('heart_rate', {'bpm': None, 'zone': 'Unknown'})
        reading.setdefault('gyroscope', {'roll': 0, 'pitch': 0, 'yaw': 0, 'activity': 'Unknown'})
        reading.setdefault('blood_pressure', {'systolic': None, 'diastolic': None})
        reading.setdefault('spo2', {'percentage': None})
        reading.setdefault('body_temperature', {'celsius': None})
        reading.setdefault('hrv', {'ms': None, 'status': 'Unknown'})
        reading.setdefault('workout_zone', {'name': 'Unknown'})
        reading.setdefault('calories_burned', {'calories': 0})
        
        normalized_data.append(reading)
    
    # Sort by timestamp (newest first)
    normalized_data.sort(key=lambda x: parse_timestamp(x.get('timestamp', '')), reverse=True)
    
    return normalized_data

def fetch_fitness_data():
    """Fetch fitness data from Lambda via API Gateway"""
    global cached_data, last_fetch_time, fetch_error_count, record_counts
    
    try:
        logger.info(f"Fetching fitness data from API: {API_URL}")
        response = requests.get(API_URL, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            fetch_error_count = 0
            
            # Handle different response formats
            if isinstance(data, dict):
                if 'body' in data:
                    try:
                        body_data = json.loads(data['body']) if isinstance(data['body'], str) else data['body']
                        if isinstance(body_data, dict) and 'Items' in body_data:
                            data = body_data['Items']
                        elif isinstance(body_data, list):
                            data = body_data
                        else:
                            data = body_data.get('items', body_data.get('data', []))
                    except:
                        data = []
                elif 'Items' in data:
                    data = data['Items']
                elif 'items' in data:
                    data = data['items']
                elif 'data' in data:
                    data = data['data']
                else:
                    if isinstance(data, dict) and data:
                        data = [data]
            
            if not isinstance(data, list):
                data = []
            
            # Update record counts
            for record in data:
                user_id = record.get('user_id', 'Unknown')
                record_counts[user_id] += 1
            
            # Normalize the fitness data
            data = normalize_fitness_data(data)
            
            # Update cache
            with fetch_lock:
                cached_data = data
                last_fetch_time = datetime.now()
            
            logger.info(f"Successfully fetched {len(data)} fitness records")
            logger.info(f"Total records per user: {dict(record_counts)}")
            
            # Check for critical alerts and send SNS notification
            critical_alerts = [d for d in data if d.get('alert_count', 0) > 0 and 
                              any('Critical' in str(a) or 'Emergency' in str(a) for a in d.get('alerts', []))]
            
            for alert in critical_alerts[:5]:
                sns_alert_data = {
                    'user_id': alert.get('user_id'),
                    'alert_type': 'Critical',
                    'alerts': alert.get('alerts', []),
                    'heart_rate': alert.get('heart_rate', {}).get('bpm'),
                    'spo2': alert.get('spo2', {}).get('percentage'),
                    'temperature': alert.get('body_temperature', {}).get('celsius'),
                    'timestamp': alert.get('display_timestamp')
                }
                if send_sns_alert_from_dashboard(sns_alert_data):
                    sns_alert_data['sent_at'] = datetime.utcnow().isoformat()
                    sns_alert_history.append(sns_alert_data)
                    if len(sns_alert_history) > MAX_ALERT_HISTORY:
                        sns_alert_history.pop(0)
            
            return data
        else:
            fetch_error_count += 1
            logger.error(f"API returned status {response.status_code} (error #{fetch_error_count})")
            
            with fetch_lock:
                if cached_data:
                    return cached_data
            return []
            
    except requests.exceptions.RequestException as e:
        fetch_error_count += 1
        logger.error(f"API request failed: {str(e)} (error #{fetch_error_count})")
        
        with fetch_lock:
            if cached_data:
                return cached_data
        
        return []

def background_fetcher():
    """Background thread to fetch data every 2 seconds"""
    logger.info("Background fetcher thread started - fetching data every 2 seconds")
    while True:
        try:
            fetch_fitness_data()
        except Exception as e:
            logger.error(f"Background fetcher error: {e}")
        time.sleep(2)

# Start background thread
fetcher_thread = threading.Thread(target=background_fetcher, daemon=True)
fetcher_thread.start()
logger.info("Real-time data fetcher initialized")

@app.route('/')
def dashboard():
    """Render the fitness dashboard"""
    return render_template('fitness_dashboard.html')

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    with fetch_lock:
        return jsonify({
            'status': 'ok',
            'data_count': len(cached_data),
            'last_update': last_fetch_time.isoformat() if last_fetch_time else None,
            'api_url': API_URL,
            'error_count': fetch_error_count,
            'sns_alert_count': len(sns_alert_history),
            'total_records': dict(record_counts)
        })

@app.route('/api/data')
def get_data():
    """API endpoint to get filtered fitness data"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        user_id = request.args.get('user_id')
        validation_status = request.args.get('validation_status')
        limit = int(request.args.get('limit', 100))
        
        with fetch_lock:
            data = cached_data.copy() if cached_data else []
        
        if not data:
            return jsonify([])
        
        # Apply date filters
        if start_date or end_date:
            filtered = []
            start = datetime.fromisoformat(start_date) if start_date else None
            end = datetime.fromisoformat(end_date) if end_date else None
            
            for record in data:
                try:
                    record_date = parse_timestamp(record.get('timestamp', ''))
                    if record_date:
                        if start and record_date < start:
                            continue
                        if end and record_date > end:
                            continue
                        filtered.append(record)
                except Exception as e:
                    continue
            data = filtered
        
        # Apply user filter
        if user_id and user_id != 'all':
            data = [d for d in data if d.get('user_id') == user_id]
        
        # Apply validation status filter
        if validation_status and validation_status != 'all':
            data = [d for d in data if d.get('validation_status') == validation_status]
        
        # Limit results
        data = data[:limit]
        
        # Add display timestamp
        for record in data:
            if 'display_timestamp' not in record:
                record['display_timestamp'] = format_timestamp_for_display(record.get('timestamp', ''))
        
        return jsonify(data)
    
    except Exception as e:
        logger.error(f"Error in get_data: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/latest')
def get_latest():
    """Get latest reading for each user"""
    try:
        with fetch_lock:
            if cached_data:
                latest_by_user = {}
                for record in cached_data:
                    user_id = record.get('user_id')
                    if user_id and user_id not in latest_by_user:
                        record_copy = record.copy()
                        record_copy['display_timestamp'] = format_timestamp_for_display(record.get('timestamp', ''))
                        latest_by_user[user_id] = record_copy
                return jsonify(list(latest_by_user.values()))
            return jsonify([])
    except Exception as e:
        logger.error(f"Error in get_latest: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/users')
def get_users():
    """Get list of unique user IDs"""
    try:
        with fetch_lock:
            if cached_data:
                users = list(set(d.get('user_id') for d in cached_data if d.get('user_id')))
                return jsonify(users)
            return jsonify([])
    except Exception as e:
        logger.error(f"Error in get_users: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats')
def get_stats():
    """Get statistics for the dashboard"""
    try:
        with fetch_lock:
            data = cached_data if cached_data else []
        
        if not data:
            return jsonify({
                'total_readings': 0,
                'alert_count': 0,
                'users': 0,
                'latest': {},
                'total_records_per_user': {}
            })
        
        total_readings = len(data)
        alert_count = sum(1 for d in data if d.get('alert_count', 0) > 0)
        unique_users = len(set(d.get('user_id') for d in data if d.get('user_id')))
        latest = data[0] if data else {}
        
        # Validation statistics
        valid_count = sum(1 for d in data if d.get('validation_status') == 'VALID')
        invalid_count = sum(1 for d in data if d.get('validation_status') == 'INVALID')
        
        # Calculate averages from last 20 readings
        recent = data[:min(20, len(data))]
        heart_rates = [d.get('heart_rate', {}).get('bpm', 0) for d in recent if d.get('heart_rate', {}).get('bpm')]
        spo2_values = [d.get('spo2', {}).get('percentage', 0) for d in recent if d.get('spo2', {}).get('percentage')]
        temps = [d.get('body_temperature', {}).get('celsius', 0) for d in recent if d.get('body_temperature', {}).get('celsius')]
        
        avg_hr = sum(heart_rates) / len(heart_rates) if heart_rates else 0
        avg_spo2 = sum(spo2_values) / len(spo2_values) if spo2_values else 0
        avg_temp = sum(temps) / len(temps) if temps else 0
        
        return jsonify({
            'total_readings': total_readings,
            'alert_count': alert_count,
            'alert_percentage': round((alert_count / total_readings) * 100, 2) if total_readings > 0 else 0,
            'unique_users': unique_users,
            'validation': {
                'valid': valid_count,
                'invalid': invalid_count,
                'valid_percentage': round((valid_count / total_readings) * 100, 2) if total_readings > 0 else 0
            },
            'averages': {
                'heart_rate': round(avg_hr, 1),
                'spo2': round(avg_spo2, 1),
                'temperature': round(avg_temp, 1)
            },
            'latest': {
                'user_id': latest.get('user_id'),
                'activity': latest.get('activity_type', 'Unknown'),
                'heart_rate': latest.get('heart_rate', {}).get('bpm'),
                'spo2': latest.get('spo2', {}).get('percentage'),
                'temperature': latest.get('body_temperature', {}).get('celsius'),
                'blood_pressure_systolic': latest.get('blood_pressure', {}).get('systolic'),
                'blood_pressure_diastolic': latest.get('blood_pressure', {}).get('diastolic'),
                'zone': latest.get('workout_zone', {}).get('name', 'Unknown'),
                'calories': latest.get('calories_burned', {}).get('calories', 0),
                'alerts': latest.get('alerts', []),
                'validation_status': latest.get('validation_status', 'UNKNOWN')
            },
            'total_records_per_user': dict(record_counts)
        })
    except Exception as e:
        logger.error(f"Error in get_stats: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/alerts')
def get_alerts():
    """Get only alert records"""
    try:
        with fetch_lock:
            data = cached_data if cached_data else []
        
        alerts = [d for d in data if d.get('alert_count', 0) > 0]
        for alert in alerts:
            alert['display_timestamp'] = format_timestamp_for_display(alert.get('timestamp', ''))
        return jsonify(alerts[:50])
    except Exception as e:
        logger.error(f"Error in get_alerts: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/validation')
def get_validation_stats():
    """Get validation statistics"""
    try:
        with fetch_lock:
            data = cached_data if cached_data else []
        
        if not data:
            return jsonify({
                'total': 0,
                'valid': 0,
                'invalid': 0,
                'validation_errors': [],
                'validation_warnings': []
            })
        
        total = len(data)
        valid = sum(1 for d in data if d.get('validation_status') == 'VALID')
        invalid = sum(1 for d in data if d.get('validation_status') == 'INVALID')
        
        # Collect common validation errors
        error_counts = defaultdict(int)
        warning_counts = defaultdict(int)
        
        for record in data:
            for error in record.get('validation_errors', []):
                error_counts[error] += 1
            for warning in record.get('validation_warnings', []):
                warning_counts[warning] += 1
        
        return jsonify({
            'total': total,
            'valid': valid,
            'invalid': invalid,
            'valid_percentage': round((valid / total) * 100, 2) if total > 0 else 0,
            'common_errors': [{'error': k, 'count': v} for k, v in error_counts.items()],
            'common_warnings': [{'warning': k, 'count': v} for k, v in warning_counts.items()]
        })
    except Exception as e:
        logger.error(f"Error in get_validation_stats: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/send_sns_alert', methods=['POST'])
def send_sns_alert_endpoint():
    """Manual SNS alert sending endpoint"""
    try:
        alert_data = request.json
        if not alert_data:
            return jsonify({'error': 'No alert data provided'}), 400
        
        result = send_sns_alert_from_dashboard(alert_data)
        
        if result:
            alert_data['sent_at'] = datetime.utcnow().isoformat()
            sns_alert_history.append(alert_data)
            if len(sns_alert_history) > MAX_ALERT_HISTORY:
                sns_alert_history.pop(0)
            
            return jsonify({
                'success': True,
                'message': 'SNS alert sent successfully',
                'data': alert_data
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to send SNS alert'
            }), 500
            
    except Exception as e:
        logger.error(f"Error in send_sns_alert_endpoint: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/sns_history')
def get_sns_history():
    """Get SNS alert history"""
    return jsonify(sns_alert_history[-20:])

@app.route('/api/debug')
def debug():
    """Debug endpoint to check API status"""
    with fetch_lock:
        sample = []
        for item in cached_data[:5]:
            sample.append({
                'raw_timestamp': item.get('timestamp'),
                'display_timestamp': format_timestamp_for_display(item.get('timestamp', '')),
                'user_id': item.get('user_id'),
                'record_id': item.get('record_id', 'unknown'),
                'heart_rate': item.get('heart_rate', {}).get('bpm'),
                'activity': item.get('activity_type'),
                'alerts': item.get('alerts', []),
                'validation_status': item.get('validation_status', 'UNKNOWN')
            })
        
        return jsonify({
            'cached_data_count': len(cached_data),
            'last_fetch_time': last_fetch_time.isoformat() if last_fetch_time else None,
            'api_url': API_URL,
            'error_count': fetch_error_count,
            'sns_alert_count': len(sns_alert_history),
            'record_counts': dict(record_counts),
            'sample_data': sample
        })

if __name__ == '__main__':
    print("\n" + "="*60)
    print("FITNESS MONITORING DASHBOARD SERVER")
    print("="*60)
    print(f"API Endpoint: {API_URL}")
    print(f"SNS Topic: {SNS_TOPIC_ARN}")
    print(f"Update Interval: 2 seconds")
    print(f"Dashboard URL: http://localhost:5000")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)