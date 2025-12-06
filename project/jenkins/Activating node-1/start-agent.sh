cat <<EOF > /tmp/start-agent.sh
#!/bin/bash
cd /tmp
curl -sO http://jenkins-service-devops-tools.mycluster-ca-tor-2-bx2-4x-04e8c71ff333c8969bc4cbc5a77a70f6-0000.ca-tor.containers.appdomain.cloud/jnlpJars/agent.jar
java -jar agent.jar \
  -url http://jenkins-service-devops-tools.mycluster-ca-tor-2-bx2-4x-04e8c71ff333c8969bc4cbc5a77a70f6-0000.ca-tor.containers.appdomain.cloud/ \
  -secret 756a6eebfbae5f6d3cab21e008a367622ae6c8953bd063880430f00b545c3017  \
  -name "node-1" \
  -webSocket \
  -workDir "/tmp/jenkins"
EOF
