# Unattended Flutter mobile development and signed delivery

For **new iOS/Android mobile apps use Flutter/Dart** unless the owner has ratified a specific exception. Native SDKs/plugins inside Flutter are normal when required; changing the app's primary framework is not. This document is a one-time setup and proof checklist, not a script to paste secrets into. For a substantive mobile product, use the optional `FORMS/FLUTTER_APP_PROFILE.md` for screens, brand, app-specific data, permissions and failure scenarios; keep root agent instructions short.

## Machine and toolchain (agent performs non-privileged steps)

- [ ] Use a **dedicated macOS build host** with sufficient disk space, approved Xcode release and Apple licence accepted by an authorised administrator. Xcode is required for iOS; an arbitrary Linux-only CI runner cannot produce signed iOS builds.
- [ ] Pin/record Flutter stable revision, Dart version, Xcode version, selected Command Line Tools and platform minimums. Verify `xcode-select -p`, `xcodebuild -version`, `flutter --version`, `flutter doctor -v` and `flutter doctor --android-licenses` where appropriate.
- [ ] Install and validate CocoaPods/SPM dependencies, Android SDK/build tools, JDK and emulator/simulator toolchains. Lock application dependencies and native toolchains to reproduce clean builds; do not blanket-upgrade during every agent session. Build output, caches and simulators: where each goes and who clears it is in `OPERATIONS/DISK.md`.
- [ ] Prove `flutter analyze`, unit/widget tests and `flutter build ios --release --no-codesign` where possible without signing, and `flutter build appbundle --release` for Android with separate test credentials.
- [ ] Provide an isolated, disposable or reliably reset CI workspace. The coding agent, company admin user, CI runner and release-signing job should have **different permissions**. A normal macOS user plus Git worktrees is not a complete sandbox; use `--dangerously-skip-permissions` only as the owner's second switch in [OPERATIONS/ELEVATED_MODE.md](../OPERATIONS/ELEVATED_MODE.md), with *real* OS/network/secret boundaries that have been tested.
- [ ] Verify a headless build after logout/reboot or scheduled restart, with the secrets service available only to the trusted signing job. A tmux session or LaunchAgent alone is not a guaranteed supervisor; test process recovery and duplicate-writer protection.
- [ ] Test the sign-in return address of each app variant (`BOOTSTRAP/QUALITY_BASELINE.md`, T24).

## Apple / iOS provisioning (authorised account holder does one-time account tasks)

- [ ] Join/verify Apple Developer Program under the **product-owning company**, agree to the latest developer agreements and assign minimum App Store Connect roles. Set stable Bundle ID, Apple Team ID, app identifier and capabilities/entitlements.
- [ ] Configure automatic or managed signing for the release pipeline: Apple distribution certificate, provisioning profiles and an App Store Connect API key of the minimum appropriate role. Keep `.p8`, private cert material and passwords in the protected vault/CI environment, **never** in the repo, agent home folder or printed commands/logs.
- [ ] Use an isolated CI keychain or temporary keychain and dedicated signing job; explicitly import and unlock only at signing time, then destroy the temporary credentials. Allow the application-building worker no access to distribution signing keys.
- [ ] Prove from an unattended trusted CI run: `flutter build ipa --release` (with the correct signed export options), verify resulting bundle ID/team/entitlements and upload to TestFlight using an App Store Connect API-authorised tool (`xcrun altool`, Transporter or maintained tooling as currently supported).
- [ ] Confirm App Store Connect shows the **same build/version and signed artefact**, not merely that a command exited 0. Test internal TestFlight distribution, application installation/launch and error reporting. Test certificate/API-token expiration recovery without uploading secrets to logs.
- [ ] Record App Store metadata, privacy disclosures, encryption/export compliance, notification permissions, account deletion and review prerequisites as applicable. **Apple review and account-holder agreements are external gates**; unattended build and upload do not guarantee unattended public App Store approval or publication.

## Android provisioning

- [ ] Create the application in the owning company's Google Play Console; record package name, signing owner, Play App Signing choice and trusted upload-key recovery.
- [ ] Store Android keystore/upload key and API/service-account credentials in protected release vault; scope Google Play API access to the relevant app, track expiry/rotation and distinguish internal testing from production tracks.
- [ ] Prove unattended `flutter build appbundle --release` on a clean runner, verify signing and exact Git revision, and upload to internal testing. Verify install, smoke test and release notes. Separate permission for promoting to public tracks if the mandate requires it.
- [ ] Record store age-rating, data safety, privacy/account deletion, in-app purchase and policy requirements where applicable. External store review/timing cannot be promised by the agent.

## Production safety and cost

- [ ] CI signed builds run only after protected tests and frozen-source validation; mandatory review and T1 gates still apply to auth, storage, payments, signing changes and release configuration.
- [ ] Reuse existing company runners only after trust-boundary assessment. Persistent self-hosted runners with access to personal Keychain or production secrets are **not** an acceptable default for untrusted PR code. Prefer ephemeral/resettable runners and a separate protected signing environment.
- [ ] Cost build hosts, macOS minutes, hosted device farms, TestFlight/test devices, Apple/Google fees, API calls, storage and artefact retention. Apply the same approved spend envelope and monitoring as web CI.
- [ ] Preserve a last-known-good signed build, release notes and verified rollback/recovery path, noting that app-store rollout rollback differs from server deployment rollback.

## End-to-end proof to record

`toolchain version -> clean checkout/pinned dependencies -> tests -> build -> signing -> upload -> store build ID -> internal install + smoke -> monitoring -> recovery exercise`, with actual links to protected CI runs and App Store Connect / Play Console evidence. If any step has not happened, record `MOBILE_RELEASE_NOT_VERIFIED` and continue allowed development rather than asking the owner to build manually or declaring the app released.

Useful official starting references: https://docs.flutter.dev/deployment/ios ; https://docs.flutter.dev/deployment/android ; https://developer.apple.com/documentation/appstoreconnectapi ; https://developer.android.com/studio/publish . Verify versions and vendor requirements at installation time.
