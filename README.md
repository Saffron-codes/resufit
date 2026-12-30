# ResuFit

One Git repository with two projects:

```
ResuFit/
├── android/   # Native Android Studio and Gradle project
├── backend/   # Stateless AI drafting service
├── docs/      # Requirements and research plan
├── design/    # Early screen flows
└── research/  # Isolated experiments
```

Open `android/` in Android Studio. Run its Gradle wrapper from that directory. See [backend/README.md](backend/README.md) for the local AI service and its offline tests. Product scope and constraints are in [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md).

The verified career profile and saved resumes belong on Android. The backend handles one cloud AI drafting request at a time and does not persist personal data. LaTeX work has stopped; the current plan is native Android PDF rendering.
