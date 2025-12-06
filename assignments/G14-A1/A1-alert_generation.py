import os
import sys
import time
from sdcclient import SdMonitorClient
from sdcclient import IbmAuthHelper
from openpyxl import Workbook, load_workbook
from datetime import datetime

# Config values for Sysdig Monitor
GUID = '3fed93bc-00f4-4651-8ce2-e73ba4b9a918'
APIKEY = 'sKP8hSd65_pS21dUDn-lSZJ3N4Wi51nxn_vv4OF2O0C0'
URL = 'https://ca-tor.monitoring.cloud.ibm.com'

# Initialize client
ibm_headers = IbmAuthHelper.get_headers(URL, APIKEY, GUID)
sdclient = SdMonitorClient(sdc_url=URL, custom_headers=ibm_headers)

# Metrics list and thresholds
metrics_list = [
    {"id": "container.name"},
    {"id": "cpu.cores.used","aggregations": {"time": "timeAvg", "group": "avg"}},
    {"id": "cpu.cores.quota.limit", "aggregations": {"time": "timeAvg", "group": "avg"}},
    {"id": "memory.bytes.used", "aggregations": {"time": "timeAvg", "group": "avg"}},
    {"id": "memory.limit.bytes", "aggregations": {"time": "timeAvg", "group": "avg"}},
    {"id": "jvm.thread.count", "aggregations": {"time": "timeAvg", "group": "avg"}},
    {"id": "net.error.count", "aggregations": {"time": "timeAvg", "group": "avg"}}
]

# Time settings for data collection
sampling = 10  # 10-second sampling interval
total_duration = 600  # Total collection time (10 minutes)

# Data structure to store container metrics
container_data = {}

# Function to append collected data for each container
def append_metrics(container_name, timestamp, metrics_values):
    if container_name not in container_data:
        container_data[container_name] = {
            metric['id']: [] for metric in metrics_list if 'id' in metric
        }
        container_data[container_name]['timestamps'] = []  # Initialize 'timestamps' key
        container_data[container_name]['limits'] = {}  # Initialize 'limits' key

    container_data[container_name]['timestamps'].append(timestamp)
    for metric_name, value in metrics_values.items():
        if metric_name in container_data[container_name]:
            container_data[container_name][metric_name].append(value)

    # Store CPU core quota limit and memory limit once
    if 'cpu.cores.quota.limit' in metrics_values:
        container_data[container_name]['limits']['cpu_quota'] = metrics_values['cpu.cores.quota.limit']
    if 'memory.limit.bytes' in metrics_values:
        container_data[container_name]['limits']['memory_limit'] = metrics_values['memory.limit.bytes']

# Function to check alerts for CPU and memory based on thresholds
def check_alerts(container_name):
    """Check if CPU or memory metrics exceed their thresholds and print alert messages."""
    metrics = container_data[container_name]
    
    # Fetch latest CPU quota and memory limit
    cpu_quota = 2.5
    memory_limit = 1048576000 #1000 Mib

    # Check CPU usage threshold (85% of CPU quota)
    if cpu_quota and len(metrics['cpu.cores.used']) >= 6:
        avg_cpu_used = sum(metrics['cpu.cores.used'][-6:]) / 6
        cpu_threshold = 0.60 * cpu_quota
        if avg_cpu_used >= cpu_threshold:
            jvm_thread_count = metrics.get('jvm.thread.count', [None])[-1]
            print(f"ALERT: CPU usage exceeded for {container_name}  for thread count {jvm_thread_count}. Avg: {avg_cpu_used}, Threshold: {cpu_threshold}")
            return True

    # Check Memory usage threshold (90% of memory limit)
    if memory_limit and len(metrics['memory.bytes.used']) >= 6:
        avg_memory_used = sum(metrics['memory.bytes.used'][-6:]) / 6
        memory_threshold = 0.80 * memory_limit
        if avg_memory_used >= memory_threshold:
            jvm_thread_count = metrics.get('jvm.thread.count', [None])[-1]
            print(f"ALERT: Memory usage exceeded for {container_name} for thread count {jvm_thread_count}. Avg: {avg_memory_used}, Threshold: {memory_threshold}")
            return True

    return False


# Main data collection and alerting logic
def main():
    #workbook_name = 'Container_Metrics.xlsx'
    #workbook = Workbook()

    #print("Collecting data for the workload...")

    # Fetch data from Sysdig (replace with actual Sysdig API call)
    ok, res = sdclient.get_data(metrics_list, -total_duration, 0, sampling, filter="kube_namespace_name='group-14'")

    if ok:
        data = res['data']

        # Process and append collected data
        for d in data:
            container_name = d['d'][0]  # Extract container name
            metrics_values = {metrics_list[i]['id']: d['d'][i] for i in range(1, len(d['d']))}
            append_metrics(container_name, datetime.now(), metrics_values)

        # Check alerts after processing data
        for container_name in container_data:
            if check_alerts(container_name):
                print(f"Alert triggered for {container_name}. Stopping the process.")
                return

    else:
        print("Error fetching data:", res)
        sys.exit(1)


if __name__ == "__main__":
    main()