FROM jenkins/jenkins@sha256:4d85f6cf5a8939647921564952d12a5a761f32a3bc520c2f4e5c3cafa7ea660f
COPY plugins.txt /opt/plugins.txt
RUN jenkins-plugin-cli --latest false --plugin-file /opt/plugins.txt
COPY jobs.json legacy.json previous.json Jenkinsfile /opt/
COPY init.groovy /usr/share/jenkins/ref/init.groovy.d/cluster.groovy.override
COPY reports.groovy /usr/share/jenkins/ref/init.groovy.d/reports.groovy.override
USER root
RUN mkdir /opt/key1 /opt/key2 && chown jenkins:jenkins /opt/key1 /opt/key2
USER jenkins
COPY config.xml /usr/share/jenkins/ref/config.xml
