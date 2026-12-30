plugins {
    id("com.android.application")
}

android {
    namespace = "com.saffroncodes.resufit.ingestionpoc"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.saffroncodes.resufit.ingestionpoc"
        minSdk = 24
        targetSdk = 35
        versionCode = 1
        versionName = "0.1"
    }

    sourceSets["main"].assets.srcDir("../../generated")
}

dependencies {
    implementation("com.tom-roush:pdfbox-android:2.0.27.0")
    // Bundled Latin model: this isolated OCR proof works without a model download.
    implementation("com.google.mlkit:text-recognition:16.0.1")
}
