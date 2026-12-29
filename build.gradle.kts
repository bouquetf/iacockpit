import org.gradle.api.artifacts.ProjectDependency

plugins {
    java
    checkstyle
    id("io.quarkus") version "3.40.2"
}

allprojects {
    group = "org.jaalon"
    version = "1.0-SNAPSHOT"

    repositories {
        mavenCentral()
    }

    pluginManager.withPlugin("java") {
        java {
            toolchain.languageVersion.set(JavaLanguageVersion.of(25))
        }
    }

    tasks.withType<JavaCompile>().configureEach {
        options.release.set(25)
        options.encoding = "UTF-8"
        options.compilerArgs.addAll(listOf("-parameters", "-Xlint:all"))
    }

    pluginManager.withPlugin("checkstyle") {
        checkstyle {
            toolVersion = "10.26.1"
            isIgnoreFailures = false
            maxErrors = 0
            maxWarnings = Int.MAX_VALUE
        }
    }
}

val quarkusPlatformGroupId = providers.gradleProperty("quarkusPlatformGroupId").get()
val quarkusPlatformArtifactId = providers.gradleProperty("quarkusPlatformArtifactId").get()
val quarkusPlatformVersion = providers.gradleProperty("quarkusPlatformVersion").get()

configure(listOf(rootProject, project(":infrastructure"), project(":workspace"), project(":modeling"), project(":legacy-actions"))) {
    pluginManager.withPlugin("java") {
        dependencies {
            implementation(enforcedPlatform("$quarkusPlatformGroupId:$quarkusPlatformArtifactId:$quarkusPlatformVersion"))
        }
    }
}

dependencies {
    implementation(project(":foundation"))
    implementation(project(":gateway"))
    implementation(project(":infrastructure"))
    implementation(project(":workspace"))
    implementation(project(":modeling"))
    implementation(project(":legacy-actions"))
    implementation("io.quarkus:quarkus-rest")
    implementation("io.quarkus:quarkus-hibernate-orm-panache")
    implementation("io.quarkus:quarkus-hibernate-validator")
    implementation("io.quarkus:quarkus-smallrye-openapi")
    implementation("io.quarkus:quarkus-jdbc-postgresql")
    implementation("io.quarkus:quarkus-flyway")
    implementation("io.quarkus:quarkus-rest-jackson")
    implementation("io.quarkus:quarkus-rest-client-jackson")
    implementation("io.quarkus:quarkus-smallrye-health")

    testImplementation("io.quarkus:quarkus-junit5")
    testImplementation("io.quarkus:quarkus-junit5-mockito")
    testImplementation("io.rest-assured:rest-assured")
}

fun Exec.npm(vararg arguments: String) {
    workingDir = file("web")
    if (org.apache.tools.ant.taskdefs.condition.Os.isFamily(org.apache.tools.ant.taskdefs.condition.Os.FAMILY_WINDOWS)) {
        commandLine("cmd", "/c", "npm", *arguments)
    } else {
        commandLine("npm", *arguments)
    }
}

val installWeb = tasks.register<Exec>("installWeb") {
    description = "Install locked web dependencies."
    inputs.files("web/package.json", "web/package-lock.json")
    outputs.dir("web/node_modules")
    npm("ci", "--no-audit", "--no-fund", "--prefer-offline")
}

val buildWeb = tasks.register<Exec>("buildWeb") {
    description = "Compile TypeScript and bundle the cockpit web application."
    dependsOn(installWeb)
    npm("run", "build")
}

val copyWeb = tasks.register<Sync>("copyWeb") {
    description = "Copy the web bundle into Quarkus static resources."
    dependsOn(buildWeb)
    from("web/dist")
    into("src/main/resources/META-INF/resources")
}

tasks.named("processResources") {
    dependsOn(copyWeb)
}

tasks.withType<Test> {
    systemProperty("java.util.logging.manager", "org.jboss.logmanager.LogManager")
}

val styleRules = rootProject.file("config/checkstyle/checkstyle.xml")
val modules = rootProject.allprojects
val verifyModules = tasks.register("verifyModules") {
    group = "verification"
    description = "Check Java conventions and project dependency boundaries."
    doLast {
        val graph = modules.associate { module ->
            val java = module.extensions.getByType<JavaPluginExtension>()
            val style = module.extensions.getByType<CheckstyleExtension>()
            check(java.toolchain.languageVersion.get().asInt() == 25 &&
                java.sourceCompatibility == JavaVersion.VERSION_25 &&
                java.targetCompatibility == JavaVersion.VERSION_25) {
                "Expected Java 25 in ${module.path}"
            }
            for (name in listOf("compileJava", "compileTestJava")) {
                val options = module.tasks.named<JavaCompile>(name).get().options
                check(options.release.orNull == 25 && options.encoding == "UTF-8" &&
                    options.compilerArgs.containsAll(listOf("-parameters", "-Xlint:all"))) {
                    "Invalid compiler settings for ${module.path} $name"
                }
            }
            check(style.toolVersion == "10.26.1" && !style.isIgnoreFailures &&
                style.maxErrors == 0 && style.maxWarnings == Int.MAX_VALUE) {
                "Invalid Checkstyle settings in ${module.path}"
            }
            for (name in listOf("checkstyleMain", "checkstyleTest")) {
                val task = module.tasks.named<Checkstyle>(name).get()
                check(task.enabled && !task.isIgnoreFailures && task.maxErrors == 0 &&
                    task.maxWarnings == Int.MAX_VALUE && task.configFile == styleRules) {
                    "Invalid Checkstyle task for ${module.path} $name"
                }
            }
            module.path to module.configurations.flatMap {
                it.dependencies.withType<ProjectDependency>().map { dependency -> dependency.path }
            }.toSet()
        }

        val visited = mutableSetOf<String>()
        val visiting = linkedSetOf<String>()
        fun visit(path: String) {
            if (path in visited) return
            check(visiting.add(path)) {
                "Project dependency cycle: ${visiting.joinToString(" -> ")} -> $path"
            }
            graph.getValue(path).forEach(::visit)
            visiting.remove(path)
            visited.add(path)
        }
        graph.keys.forEach(::visit)
        check(graph.getValue(":gateway") == setOf(":foundation")) {
            "Gateway must depend only on foundation"
        }
        check(graph.getValue(":").containsAll(listOf(":gateway", ":foundation"))) {
            "The application must assemble gateway and foundation"
        }
        check(graph.getValue(":foundation").isEmpty()) {
            "Foundation must not depend on other projects"
        }
    }
}

tasks.named("check") { dependsOn(verifyModules) }
tasks.named("quarkusBuild") { dependsOn(verifyModules) }

// Keep the shared verification task intact and enforce the additional module boundaries.
verifyModules.configure {
    doLast {
        val graph = modules.associate { module ->
            module.path to module.configurations.flatMap {
                it.dependencies.withType<ProjectDependency>().map { dependency -> dependency.path }
            }.toSet()
        }
        check(graph.getValue(":infrastructure") == setOf(":foundation", ":gateway")) {
            "Infrastructure must depend only on foundation and gateway"
        }
        check(graph.getValue(":workspace") == setOf(":foundation", ":infrastructure")) {
            "Workspace must depend only on foundation and infrastructure"
        }
        check(graph.getValue(":modeling") == setOf(":foundation", ":infrastructure")) {
            "Modeling must depend only on foundation and infrastructure"
        }
        check(graph.getValue(":legacy-actions") == setOf(":foundation", ":infrastructure")) {
            "Legacy actions must depend only on foundation and infrastructure"
        }
        check(graph.getValue(":").containsAll(listOf(":gateway", ":foundation", ":infrastructure", ":workspace", ":modeling", ":legacy-actions"))) {
            "The application must assemble gateway, foundation, infrastructure, workspace, modeling and legacy actions"
        }
    }
}
