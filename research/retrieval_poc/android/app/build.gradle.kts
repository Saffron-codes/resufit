plugins {
    id("com.android.application")
}

android {
    namespace = "com.saffroncodes.resufit.retrievalpoc"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.saffroncodes.resufit.retrievalpoc"
        minSdk = 24
        targetSdk = 35
        versionCode = 1
        versionName = "0.1"
    }

    sourceSets["main"].assets.srcDir("../../generated")
    androidResources.noCompress += "tflite"
}

dependencies {
    implementation("com.google.mediapipe:tasks-text:1.2.3")
}
