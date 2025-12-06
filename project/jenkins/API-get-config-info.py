import requests, jenkins, datetime, time
from requests.auth import HTTPBasicAuth

# Jenkins server details
jenkins_url = 'http://jenkins-service-devops-tools.mycluster-ca-tor-2-bx2-4x-04e8c71ff333c8969bc4cbc5a77a70f6-0000.ca-tor.containers.appdomain.cloud/'
jenkins_config_url = 'http://jenkins-service-devops-tools.mycluster-ca-tor-2-bx2-4x-04e8c71ff333c8969bc4cbc5a77a70f6-0000.ca-tor.containers.appdomain.cloud/computer/api/xml'
job_names = ['CalcProject', 'test-python']

username = 'g2campos' # Replace with your credentials
password = '111aa318715584a49d05139b05b9be2f10' # Replace with your credentials
server = jenkins.Jenkins(jenkins_url,username,password) # Connect to jenkins
server_2 = jenkins.Jenkins(jenkins_config_url,username,password)

response = requests.get(jenkins_config_url, auth=(username, password))

# Log response details
print("HTTP Status Code:", response.status_code)
print("HTTP Response Headers:", response.headers)
print("HTTP Response Body:", response.text)

# Check for success
if response.status_code == 200:
    print("Successfully retrieved data")
else:
    print("Failed to retrieve data")

#enable_job(name)
#disable_job(name)
#stop_build(name, number)
#get_node_info(name, depth=0)
#get_node_config(name)
#reconfig_node(name,config_xml)