#!/usr/bin/env python

import sys
from sdcclient import SdMonitorClient
from sdcclient import IbmAuthHelper
from openpyxl import Workbook

# Config values for Sysdig Monitor
GUID = '3fed93bc-00f4-4651-8ce2-e73ba4b9a918'
APIKEY = 'sKP8hSd65_pS21dUDn-lSZJ3N4Wi51nxn_vv4OF2O0C0'
URL = 'https://ca-tor.monitoring.cloud.ibm.com'

# Initialize client
ibm_headers = IbmAuthHelper.get_headers(URL, APIKEY, GUID)
sdclient = SdMonitorClient(sdc_url=URL, custom_headers=ibm_headers)

# Metrics list to export (CPU, Memory, and Network Error Count)
metrics = [
    {"id": "container.name"},
    {"id": "cpu.cores.used", "aggregations": {"time": "timeAvg", "group": "avg"}},
    {"id": "cpu.cores.quota.limit", "aggregations": {"time": "timeAvg", "group": "avg"}},
    {"id": "memory.limit.bytes", "aggregations": {"time": "timeAvg", "group": "avg"}},
    {"id": "memory.bytes.used", "aggregations": {"time": "timeAvg", "group": "avg"}},
    {"id": "net.error.count", "aggregations": {"time": "timeAvg", "group": "avg"}}
]

# Data filter and time window
filter = "kube_namespace_name='group-14'"
start = -660
end = 0
sampling = 10

# Data structure to store container metrics
container_data = {}
# Function to check alerts for CPU and memory based on thresholds
def check_alerts(container_name):
    """Check if CPU or memory metrics exceed their thresholds and print alert messages."""
    metrics = container_data[container_name]
    
    # Fetch latest CPU quota and memory limit
    cpu_quota = metrics['cpu.cores.quota.limit'][-1] if metrics['cpu.cores.quota.limit'] else None
    memory_limit = metrics['memory.limit.bytes'][-1] if metrics['memory.limit.bytes'] else None

    # Check CPU usage threshold (85% of CPU quota)
    if cpu_quota and len(metrics['cpu.cores.used']) >= 6:
        avg_cpu_used = sum(metrics['cpu.cores.used'][-6:]) / 6
        cpu_threshold = 0.85 * cpu_quota
        if avg_cpu_used >= cpu_threshold:
            jvm_thread_count = metrics.get('jvm.thread.count', [None])[-1]
            print(f"ALERT: CPU usage exceeded for {container_name}  for thread count {jvm_thread_count}. Avg: {avg_cpu_used}, Threshold: {cpu_threshold}")
            return True

    # Check Memory usage threshold (90% of memory limit)
    if memory_limit and len(metrics['memory.bytes.used']) >= 6:
        avg_memory_used = sum(metrics['memory.bytes.used'][-6:]) / 6
        memory_threshold = 0.90 * memory_limit
        if avg_memory_used >= memory_threshold:
            jvm_thread_count = metrics.get('jvm.thread.count', [None])[-1]
            print(f"ALERT: Memory usage exceeded for {container_name} for thread count {jvm_thread_count}. Avg: {avg_memory_used}, Threshold: {memory_threshold}")
            return True

    return False



# Load data
ok, res = sdclient.get_data(metrics, start, end, sampling, filter=filter, datasource_type='container')

# Create separate workbooks for CPU, Memory, and Network Error Count metrics
wb_cpu = Workbook()
wb_memory = Workbook()
wb_net_error = Workbook()

if ok:
    data = res['data']

    # Separate CPU, memory, and net error count data by container
    container_data_cpu = {}
    container_data_memory = {}
    container_data_net_error = {}

    for d in data:
        container_name = d['d'][0]  # Assuming container name is in the first position

        # Skip containers for services that include "acmeair-main"
        if "acmeair-main" in container_name:
            continue

        cpu_cores_used = d['d'][1]  # CPU cores used value
        cpu_cores_limit = d['d'][2]  # CPU cores quota limit value
        memory_bytes_used = d['d'][3]  # Memory bytes used value
        memory_limit = d['d'][4]  # Memory limit value
        net_error_count = d['d'][5]  # Net error count value

        # Organize CPU data
        if container_name not in container_data_cpu:
            container_data_cpu[container_name] = []
        container_data_cpu[container_name].append((cpu_cores_used, cpu_cores_limit))

        # Organize Memory data
        if container_name not in container_data_memory:
            container_data_memory[container_name] = []
        container_data_memory[container_name].append((memory_bytes_used, memory_limit))

        # Organize Net Error data
        if container_name not in container_data_net_error:
            container_data_net_error[container_name] = []
        container_data_net_error[container_name].append(net_error_count)

    # Create Dashboard for CPU-related metrics
    dashboard_sheet_cpu = wb_cpu.create_sheet(title="dashboard")
    dashboard_sheet_cpu.append(["Container Name", "CPU Cores Used", "CPU Core Quota Limit"])

    # Save CPU-related metrics
    for container_name, metrics in container_data_cpu.items():
        ws_cpu = wb_cpu.create_sheet(title=container_name)
        ws_cpu.append(["Time (seconds)", "CPU Cores Used", "CPU Core Quota Limit"])

        for index, (cpu_value, cpu_limit_value) in enumerate(metrics, start=1):
            time_seconds = index * sampling  # Calculate time based on sampling interval
            ws_cpu.append([time_seconds, cpu_value, cpu_limit_value])
            
            # Add to the dashboard summary
            dashboard_sheet_cpu.append([container_name, cpu_value, cpu_limit_value])

    # Remove default sheet if not needed
    if "Sheet" in wb_cpu.sheetnames:
        del wb_cpu["Sheet"]

    wb_cpu.save("MAPE-K Loop - Analysis - CPU Metrics.xlsx")

    # Create Dashboard for Memory-related metrics
    dashboard_sheet_memory = wb_memory.create_sheet(title="dashboard")
    dashboard_sheet_memory.append(["Container Name", "Memory Bytes Used", "Memory Limit Bytes"])

    # Save Memory-related metrics
    for container_name, metrics in container_data_memory.items():
        ws_memory = wb_memory.create_sheet(title=container_name)
        ws_memory.append(["Time (seconds)", "Memory Bytes Used", "Memory Limit Bytes"])

        for index, (mem_value, mem_limit_value) in enumerate(metrics, start=1):
            time_seconds = index * sampling  # Calculate time based on sampling interval
            ws_memory.append([time_seconds, mem_value, mem_limit_value])
            
            # Add to the dashboard summary
            dashboard_sheet_memory.append([container_name, mem_value, mem_limit_value])

    # Remove default sheet if not needed
    if "Sheet" in wb_memory.sheetnames:
        del wb_memory["Sheet"]

    wb_memory.save("MAPE-K Loop - Analysis - Memory Metrics.xlsx")

    # Create Dashboard for Net Error Count-related metrics
    dashboard_sheet_net_error = wb_net_error.create_sheet(title="dashboard")
    dashboard_sheet_net_error.append(["Container Name", "Net Error Count"])

    # Save Net Error Count-related metrics
    for container_name, metrics in container_data_net_error.items():
        ws_net_error = wb_net_error.create_sheet(title=container_name)
        ws_net_error.append(["Time (seconds)", "Net Error Count"])

        for index, net_error_value in enumerate(metrics, start=1):
            time_seconds = index * sampling  # Calculate time based on sampling interval
            ws_net_error.append([time_seconds, net_error_value])
            
            # Add to the dashboard summary
            dashboard_sheet_net_error.append([container_name, net_error_value])

    # Remove default sheet if not needed
    if "Sheet" in wb_net_error.sheetnames:
        del wb_net_error["Sheet"]

    wb_net_error.save("MAPE-K Loop - Analysis - Error Metrics.xlsx")
    # Check alerts after processing data
    for container_name in container_data:
        if check_alerts(container_name):
            print(f"Alert triggered for {container_name}. Stopping the process.")
            sys.exit(1)
else:
    print(res)
    sys.exit(1)
