plugins {
    id("net.fabricmc.fabric-loom") version "1.17.12"
    id("com.iamkaf.teakit") version "0.19.0"
}

group = "com.iamkaf.setupteakit"
version = "NOT_PUBLISHABLE"

repositories {
    mavenCentral()
}

dependencies {
    minecraft("com.mojang:minecraft:26.2")
    implementation("net.fabricmc:fabric-loader:0.19.3")
    implementation("net.fabricmc.fabric-api:fabric-api:0.155.2+26.2")
    runtimeOnly("com.iamkaf.teakit:teakit-fabric:0.19.0+26.2") {
        // This fixture does not need the optional Mod Menu and C2ME development mods.
        exclude(group = "maven.modrinth", module = "modmenu")
        exclude(group = "maven.modrinth", module = "VSNURh3q")
    }
}

java {
    toolchain.languageVersion.set(JavaLanguageVersion.of(25))
}

teakit {
    testDirectories.add("test/teakit")
    timeoutSeconds.set(600)
    failOnRuntimeIncomplete.set(true)
}

loom {
    runs.named("client") {
        // TeaKit supplies launch properties to Gradle; forward them to the game JVM.
        System.getProperties().stringPropertyNames()
            .filter { it.startsWith("teakit.") }
            .forEach { property(it, System.getProperty(it)) }
    }
}
