plugins {
    `java-library`
    checkstyle
}

dependencies {
    api(project(":foundation"))
    implementation(project(":infrastructure"))
    implementation("io.quarkus:quarkus-smallrye-openapi")
    implementation("io.quarkus:quarkus-hibernate-orm-panache")
    implementation("io.quarkus:quarkus-hibernate-validator")
    implementation("io.quarkus:quarkus-rest")
}
