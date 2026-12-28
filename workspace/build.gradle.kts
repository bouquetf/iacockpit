plugins {
    `java-library`
    checkstyle
}

dependencies {
    api(project(":foundation"))
    implementation(project(":infrastructure"))
    implementation("com.networknt:json-schema-validator:2.0.1")
    implementation("org.yaml:snakeyaml")
    implementation("io.quarkus:quarkus-smallrye-openapi")
    implementation("io.quarkus:quarkus-hibernate-orm-panache")
    implementation("io.quarkus:quarkus-hibernate-validator")
    implementation("io.quarkus:quarkus-rest")
}
