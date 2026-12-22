// Proyecto de un solo módulo: todo vive en la raíz del repo para subir pocos archivos.
// El motor (Save Garage) no está en el repo: el workflow lo descarga y lo deja en assets/sg.zip.
plugins {
    id("com.android.application") version "8.7.3"
    id("org.jetbrains.kotlin.android") version "2.0.21"
    id("com.chaquo.python") version "17.2.0"
}

android {
    namespace = "com.nerorhoads.taller"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.nerorhoads.taller"
        minSdk = 29
        targetSdk = 35
        // Cada compilación de GitHub Actions sube el número de versión: se actualiza sin desinstalar
        versionCode = (System.getenv("GITHUB_RUN_NUMBER") ?: "1").toInt()
        versionName = "0.2." + (System.getenv("GITHUB_RUN_NUMBER") ?: "0")
        ndk { abiFilters += listOf("arm64-v8a") }
    }

    // Firma fija desde los Secrets KEYSTORE_BASE64 y KEYSTORE_PASSWORD (alias "colibri")
    signingConfigs {
        create("colibri") {
            storeFile = file("colibri.jks")
            storePassword = System.getenv("KEYSTORE_PASSWORD")
            keyAlias = "colibri"
            keyPassword = System.getenv("KEYSTORE_PASSWORD")
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("colibri")
        }
    }

    sourceSets["main"].apply {
        manifest.srcFile("AndroidManifest.xml")
        java.srcDirs("src")
        assets.srcDirs("assets")
        res.srcDirs("res")
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
    lint { checkReleaseBuilds = false }
    // El zip del motor ya viene comprimido
    androidResources { noCompress += listOf("zip") }
}

chaquopy {
    defaultConfig {
        version = "3.13"
        pip {
            install("cryptography==42.0.8")
        }
    }
    sourceSets {
        getByName("main") {
            srcDir("python")
        }
    }
}
