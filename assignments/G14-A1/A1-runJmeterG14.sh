#!/bin/bash
GROUP=14
if [ "$GROUP" -eq 0 ]; then
    echo "Error: please update your group number!"
    exit 1  
fi
HOST=$(oc get route acmeair-main-route -n group-${GROUP} --template='{{ .spec.host }}')
PORT=80

THREAD=1000
USER=999
DURATION=600
RAMP=0
DELAY=0

echo HOST=${HOST}
echo PORT=${PORT}
echo THREAD=${THREAD}
echo USER=${USER}
echo DURATION=${DURATION}
echo RAMP=${RAMP}
echo DELAY=${DELAY}

curl http://${HOST}/booking/loader/load
echo ""
curl http://${HOST}/flight/loader/load
echo ""
curl http://${HOST}/customer/loader/load?numCustomers=10000
echo ""

jmeter -n -t acmeair-jmeter/scripts/AcmeAir-microservices-mpJwt.jmx \
 -DusePureIDs=true \
 -JHOST=${HOST} \
 -JPORT=${PORT} \
 -JTHREAD=${THREAD} \
 -JUSER=${USER} \
 -JDURATION=${DURATION} \
 -JRAMP=${RAMP} \
 -JDELAY=${DELAY}

if [ $? -eq 0 ]; then
    echo "JMeter test completed successfully. Now starting monitoring script."
    
    # Execute the Python monitoring script
    python monitor_sample.py
	    if [ $? -eq 0 ]; then
        echo "Monitoring script executed successfully."
    else
        echo "Error: Monitoring script failed to execute."
    fi
else
    echo "Error: JMeter test failed."
    exit 1
fi

if [ $? -eq 0 ]; then
    echo "JMeter test completed successfully. Now starting analysis script."
    
    # Execute the Python monitoring script
    python alert_generation.py
	    if [ $? -eq 0 ]; then
        echo "Analysis script executed successfully."
    else
        echo "Error: Analysis script failed to execute."
    fi
else
    echo "Error: JMeter test failed."
    exit 1
fi