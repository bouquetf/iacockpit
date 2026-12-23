// Negative test: gradlew -I gradle/invalid-conventions.init.gradle.kts verifyModules
gradle.projectsEvaluated {
    rootProject.project(":foundation").tasks.named<JavaCompile>("compileJava") {
        options.compilerArgs.remove("-Werror")
    }
}
