plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.compose)
}

android {
    namespace = "com.saffroncodes.resufit"
    compileSdk {
        version = release(37)
    }

    defaultConfig {
        applicationId = "com.saffroncodes.resufit"
        minSdk = 24
        targetSdk = 37
        versionCode = 1
        versionName = "1.0"

        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    buildTypes {
        debug {
            // Set -PresufitBackendUrl=http://127.0.0.1:8765/ with adb reverse on a device.
            val backendUrl = providers.gradleProperty("resufitBackendUrl")
                .getOrElse("http://10.0.2.2:8765/")
            require(Regex("^http://(10\\.0\\.2\\.2|127\\.0\\.0\\.1):[0-9]{1,5}/$").matches(backendUrl)) {
                "Debug backend URL must target the emulator host or adb reverse localhost."
            }
            buildConfigField("String", "BACKEND_URL", "\"$backendUrl\"")
        }
        release {
            buildConfigField("String", "BACKEND_URL", "\"\"")
            optimization {
                enable = true
                packageScope = setOf("androidx.**", "kotlin.**", "kotlinx.**")
            }
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }
    buildFeatures {
        compose = true
        buildConfig = true
    }
}

dependencies {
    implementation(platform(libs.androidx.compose.bom))
    implementation(libs.androidx.activity.compose)
    implementation(libs.androidx.compose.material3)
    implementation(libs.androidx.compose.ui)
    implementation(libs.androidx.compose.ui.graphics)
    implementation(libs.androidx.compose.ui.tooling.preview)
    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.lifecycle.runtime.ktx)
    implementation(libs.androidx.lifecycle.viewmodel.ktx)
    testImplementation(libs.junit)
    testImplementation("org.json:json:20180813")
    androidTestImplementation(platform(libs.androidx.compose.bom))
    androidTestImplementation(libs.androidx.compose.ui.test.junit4)
    androidTestImplementation(libs.androidx.espresso.core)
    androidTestImplementation(libs.androidx.junit)
    debugImplementation(libs.androidx.compose.ui.test.manifest)
    debugImplementation(libs.androidx.compose.ui.tooling)
}
