plugins {
    `java-library`
    checkstyle
}

dependencies {
    implementation(project(":foundation"))
    implementation(project(":infrastructure"))
    implementation("io.quarkus:quarkus-hibernate-validator")
    implementation("io.quarkus:quarkus-rest-jackson")
    implementation("io.quarkus:quarkus-hibernate-orm-panache")
    implementation("io.quarkus:quarkus-smallrye-openapi")
}
