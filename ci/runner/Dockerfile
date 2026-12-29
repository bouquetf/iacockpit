FROM eclipse-temurin:25-jdk@sha256:a3004be8af9de358fb952d3535a3c3475d16d32430b9dff29f91a6fb8f9c8677 AS jdk
FROM node:22.20.0-slim@sha256:b21fe589dfbe5cc39365d0544b9be3f1f33f55f3c86c87a76ff65a02f8f5848e AS tools
COPY --from=jdk /opt/java/openjdk /opt/java/openjdk
ENV JAVA_HOME=/opt/java/openjdk PATH="/opt/java/openjdk/bin:${PATH}"
ENV HOME=/tmp/home GRADLE_USER_HOME=/tmp/home/gradle npm_config_cache=/tmp/home/npm CI=true
COPY wrapper.sha256 /opt/
FROM tools AS acquire
ADD --checksum=sha256:9db3c9d5d74fa870b261b64a3082412e1bd6e22e9fa98f4737b1bff8af9cc64d https://repo.maven.apache.org/maven2/org/jacoco/org.jacoco.agent/0.8.13/org.jacoco.agent-0.8.13.jar /opt/coverage/agent.jar
ADD --checksum=sha256:514c23df6cfd015d7d83c10a792e35ab68a7b7e82f3d6a3a4481762c132e33a9 https://repo.maven.apache.org/maven2/org/jacoco/org.jacoco.core/0.8.13/org.jacoco.core-0.8.13.jar /opt/coverage/core.jar
COPY Coverage.java /opt/coverage/
RUN cd /opt/coverage && jar xf agent.jar jacocoagent.jar && javac -cp core.jar Coverage.java && chmod 444 *.jar
ADD --checksum=sha256:5790e99b92fb0d3c423aebe524222fbb7b835e7088bafcc4f241f93f73845b00 https://repo.maven.apache.org/maven2/org/openapitools/openapi-generator-cli/7.28.0/openapi-generator-cli-7.28.0.jar /opt/generator.jar
RUN chmod 444 /opt/generator.jar
WORKDIR /trusted
ADD source.tar .
RUN sha256sum -c /opt/wrapper.sha256 && printf '\ndistributionSha256Sum=b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b\n' >>gradle/wrapper/gradle-wrapper.properties && sh gradlew --version
RUN QUARKUS_DATASOURCE_DEVSERVICES_ENABLED=false sh gradlew --no-daemon --max-workers=3 installWeb compileJava compileTestJava checkstyleMain checkstyleTest verifyModules test --tests '*ActionStateTest' quarkusBuild
# Fail acquisition if any Gradle artifact, version or path changes.
RUN cd /tmp/home/gradle/caches/modules-2/files-2.1 && \
    find . -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > /opt/dependencies.sha256 && \
    echo '92a06b20dcb4f3ae83940f1524bba4bb9b1fe56a19a556246be52b836763d6a8  /opt/dependencies.sha256' | sha256sum -c -
RUN sha256sum web/package-lock.json web/package.json web/openapitools.json web/eslint.config.js \
    web/tsconfig*.json web/vite.config.ts config/checkstyle/* > /opt/controls.sha256
# The distribution lives on the read-only root. Only wrapper lock files are writable.
RUN sed -i 's/^distributionBase=.*/distributionBase=PROJECT/' gradle/wrapper/gradle-wrapper.properties && \
    mkdir /opt/locks && cd /tmp/home/gradle && find wrapper -type f -name '*.ok' -exec cp --parents {} /opt/locks/ \;
FROM tools
COPY --from=acquire /opt/coverage /opt/coverage
COPY --from=acquire /opt/dependencies.sha256 /opt/
COPY --from=acquire /trusted/gradlew /opt/bootstrap/
COPY --from=acquire /trusted/gradle/wrapper /opt/bootstrap/gradle/wrapper
COPY --from=acquire /tmp/home/gradle/wrapper /opt/bootstrap/wrapper
COPY --from=acquire /opt/locks/wrapper /opt/cache/gradle/wrapper
COPY --from=acquire /tmp/home/gradle/caches/modules-2 /opt/cache/gradle/caches/modules-2
COPY --from=acquire /tmp/home/npm/_cacache /opt/cache/npm/_cacache
COPY --from=acquire /trusted/web/node_modules/typescript /opt/node_modules/typescript
COPY --from=acquire /trusted/web/scripts/normalize-client.mjs /opt/
COPY --from=acquire /opt/generator.jar /opt/
COPY step.sh contract.mjs verify.gradle /opt/
COPY --from=acquire /opt/controls.sha256 /opt/
ENV npm_config_offline=true QUARKUS_DATASOURCE_JDBC_URL=jdbc:postgresql://db:5432/iacockpit QUARKUS_DATASOURCE_DEVSERVICES_ENABLED=false
USER node
WORKDIR /tmp
CMD ["sleep", "infinity"]
