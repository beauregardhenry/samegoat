import Foundation
#if os(macOS)
import AppKit
#endif

/// Lets scripts/take-screenshots.sh stage each App Store screenshot with launch
/// arguments instead of taps. Only Local builds read them; elsewhere every value is nil.
///
///   -screenshotMember Ava       load the demo family if needed and use the app as Ava
///   -screenshotSection rewards  open on that section
///   -screenshotWindow 1440x900  (Mac) size the window in points and use the light appearance;
///                               on a Retina screen the window captures at 2880 x 1800
enum ScreenshotSetup {
    #if LOCAL_ONLY
    static let member = UserDefaults.standard.string(forKey: "screenshotMember")
    static let section = UserDefaults.standard.string(forKey: "screenshotSection").flatMap(AppSection.init(rawValue:))
    #else
    static let member: String? = nil
    static let section: AppSection? = nil
    #endif

    /// Loads the demo family on first launch and switches to the requested member (and on the
    /// Mac sizes the window).
    @MainActor
    static func apply(households: [Household], identity: Identity, sharedDevice: SharedDevice, service: HouseholdService) {
        #if LOCAL_ONLY && os(macOS)
        applyWindow()
        #endif
        #if LOCAL_ONLY
        guard let name = member, let userID = identity.userID else { return }
        let household = households.first ?? (try? service.loadDemoHousehold(userID: userID))
        guard let target = household?.memberList.first(where: { $0.displayName == name }) else { return }
        sharedDevice.isEnabled = false
        identity.actAs(target)
        #endif
    }

    #if LOCAL_ONLY && os(macOS)
    /// Sizes the main window for Mac App Store screenshots. Runs a moment after launch, once
    /// SwiftUI has restored the window's last frame, so the requested size wins.
    @MainActor
    private static func applyWindow() {
        guard let value = UserDefaults.standard.string(forKey: "screenshotWindow") else { return }
        let parts = value.split(separator: "x").compactMap { Double($0) }
        guard parts.count == 2 else { return }
        NSApp.appearance = NSAppearance(named: .aqua)
        DispatchQueue.main.asyncAfter(deadline: .now() + 1.5) {
            guard let window = NSApp.windows.first(where: { $0.isVisible && $0.canBecomeMain }),
                  let screen = window.screen ?? NSScreen.main else {
                NSLog("screenshotWindow: no window among %d", NSApp.windows.count)
                return
            }
            let size = NSSize(width: parts[0], height: parts[1])
            let visible = screen.visibleFrame
            let origin = NSPoint(x: visible.midX - size.width / 2, y: visible.midY - size.height / 2)
            window.setFrame(NSRect(origin: origin, size: size), display: true)
        }
    }
    #endif
}
