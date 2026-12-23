// Negative test: gradlew -I gradle/cycle.init.gradle.kts verifyModules
gradle.projectsEvaluated {
    val foundation = rootProject.project(":foundation")
    foundation.dependencies.add("implementation", foundation.dependencies.project(":"))
}
