pluginManagement {
    repositories {
        maven("https://maven.fabricmc.net")
        maven("https://maven.kaf.sh") {
            content { includeGroup("com.iamkaf.teakit") }
        }
        gradlePluginPortal()
    }
}

rootProject.name = "setup-teakit-test"
