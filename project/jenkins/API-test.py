import requests, jenkins, datetime, time, pandas as pd, threading, os, subprocess, sys, fnmatch, platform, yaml, re
from sdcclient import SdMonitorClient
from sdcclient import IbmAuthHelper
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference, Series
import numpy as np
# Jenkins server details
jenkins_url = 'http://jenkins-service-devops-tools.mycluster-ca-tor-2-bx2-4x-04e8c71ff333c8969bc4cbc5a77a70f6-0000.ca-tor.containers.appdomain.cloud/'

username = 'g2campos' # Replace with your credentials
password = '12345678' # Replace with your credentials
server = jenkins.Jenkins(jenkins_url, username, password)  # Connect to Jenkins


# IBM Cloud details
GUID = '3fed93bc-00f4-4651-8ce2-e73ba4b9a918'
APIKEY = 'romxT2UokCNovPFym7zlpdhMqV6xPEEiLiBGbl7pGrfW'
URL = 'https://ca-tor.monitoring.cloud.ibm.com'

# Initialize client
ibm_headers = IbmAuthHelper.get_headers(URL, APIKEY, GUID)
sdclient = SdMonitorClient(sdc_url=URL, custom_headers=ibm_headers)

# Metrics list to export (CPU, Memory, and Network Error Count)
metrics_to_collect = [
    {"id": "container.name"},
    {"id": "cpu.cores.used", "aggregations": {"time": "timeAvg", "group": "avg"}},
    {"id": "cpu.cores.quota.limit", "aggregations": {"time": "timeAvg", "group": "avg"}},
    {"id": "memory.bytes.used", "aggregations": {"time": "timeAvg", "group": "avg"}},
    {"id": "memory.limit.bytes", "aggregations": {"time": "timeAvg", "group": "avg"}}
]

# Data filter and time window
filter = "kube_namespace_name='devops-tools'"
start = -30
end = 0
sampling = 10

def stop_and_retrigger_jobs(jobs_to_retrigger):
    """
    Stops and retriggers the jobs appearing in the dictionary.

    Args:
        jobs_to_retrigger (list): List of dictionaries containing job information (name, number, url, node, executor).
    """
    for job in jobs_to_retrigger:
        job_name = job['name']
        build_number = job['number']
        print(f"Processing job: {job_name}, Build Number: {build_number}")

        # Stop the running job
        try:
            print(f"Stopping job: {job_name}, Build Number: {build_number}")
            server.stop_build(job_name, build_number)
            time.sleep(2)  # Give Jenkins some time to stop the job
            print(f"Successfully stopped job: {job_name}, Build Number: {build_number}")
        except Exception as e:
            print(f"Failed to stop job: {job_name}, Build Number: {build_number}. Error: {str(e)}")

        # Retrigger the job
        try:
            print(f"Retriggering job: {job_name}")
            server.build_job(job_name)
            print(f"Successfully retriggered job: {job_name}")
        except Exception as e:
            print(f"Failed to retrigger job: {job_name}. Error: {str(e)}")

if __name__ == "__main__":
    # Example dictionary from your output
    jobs_to_retrigger = [
        {
            'name': 'job-06',
            'number': 1,
            'url': 'http://jenkins-service-devops-tools.mycluster-ca-tor-2-bx2-4x-04e8c71ff333c8969bc4cbc5a77a70f6-0000.ca-tor.containers.appdomain.cloud/job/job-06/1/',
            'node': 'node-1',
            'executor': 0
        },
        {
            'name': 'job-05',
            'number': 1,
            'url': 'http://jenkins-service-devops-tools.mycluster-ca-tor-2-bx2-4x-04e8c71ff333c8969bc4cbc5a77a70f6-0000.ca-tor.containers.appdomain.cloud/job/job-05/1/',
            'node': 'node-1',
            'executor': 1
        }
    ]

    stop_and_retrigger_jobs(jobs_to_retrigger)