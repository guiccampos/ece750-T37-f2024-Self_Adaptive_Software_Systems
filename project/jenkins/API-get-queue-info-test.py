import requests, jenkins, datetime, time
from requests.auth import HTTPBasicAuth

# Jenkins server details
jenkins_url = 'http://jenkins-service-devops-tools.mycluster-ca-tor-2-bx2-4x-04e8c71ff333c8969bc4cbc5a77a70f6-0000.ca-tor.containers.appdomain.cloud/'
job_names = ['CalcProject', 'test-python']

username = 'g2campos' # Replace with your credentials
password = '111aa318715584a49d05139b05b9be2f10' # Replace with your credentials
server = jenkins.Jenkins(jenkins_url,username,password) # Connect to jenkins

def get_queue_info():
    queue_info = server.get_queue_info()  # Fetch queue information
    if queue_info:
        print("Current Jobs in Queue:")
        for item in queue_info:
            job_name = item.get('task', {}).get('name', 'Unknown Job')
            reason = item.get('why', 'No reason provided')
            in_queue_since = item.get('inQueueSince', 0)
            print(f"Job: {job_name}, Waiting Since: {in_queue_since}, Reason: {reason}")
    else:
        print("No jobs in queue.")

get_queue_info()