# ScamGuard Android – Member 1 Starter

This is the initial Android application foundation for the ScamGuard project.

## Technology
- Kotlin
- Jetpack Compose
- Material 3
- Retrofit (dependency included for the upcoming Backend integration)
- Light and Dark themes

## Open in Android Studio
1. Extract `ScamGuard_Android.zip`.
2. Open the extracted `ScamGuard_Android` folder in Android Studio.
3. Use JDK 17.
4. Allow Gradle sync and install the Android SDK Platform 35 if prompted.
5. Run the `app` configuration on an emulator or Android device.

## Current screens
- Dashboard
- SMS Scanner
- URL Checker
- Scan History
- Settings with Light/Dark mode

## Important implementation note
The current SMS and URL checks are **local demonstration logic only**. They are not a real AI or phishing-detection verdict. The Retrofit dependencies and Internet permission are included as preparation for connecting the actual FastAPI endpoints supplied by the Backend member.

Do not present demo results as validated security decisions. The API base URL and endpoint contracts must be confirmed with the Backend member before integration.

## Package
`com.scamguard.app`

## Next development step
Confirm the Backend API base URL and request/response JSON schema, then implement the Retrofit service, repository, loading/error states, and real result mapping.
