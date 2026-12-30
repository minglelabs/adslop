import UIKit
import WebKit
import UniformTypeIdentifiers

@main final class AppDelegate: UIResponder, UIApplicationDelegate {
  var window: UIWindow?
  func application(_ a: UIApplication, didFinishLaunchingWithOptions o: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
    window = UIWindow(frame: UIScreen.main.bounds); window?.rootViewController = Page(); window?.makeKeyAndVisible(); return true
  }
}

// The site, whole, inside the app: every address adslop://app/... is a file of the www folder
final class Page: UIViewController, WKNavigationDelegate, WKUIDelegate {
  private var web: WKWebView!
  override var preferredStatusBarStyle: UIStatusBarStyle { .lightContent }
  override func viewDidLoad() {
    super.viewDidLoad(); view.backgroundColor = UIColor(named: "Launch")
    let c = WKWebViewConfiguration(); c.setURLSchemeHandler(Files(), forURLScheme: "adslop")
    c.allowsInlineMediaPlayback = true; c.mediaTypesRequiringUserActionForPlayback = []
    web = WKWebView(frame: view.bounds, configuration: c); web.autoresizingMask = [.flexibleWidth, .flexibleHeight]
    web.isOpaque = false; web.backgroundColor = .clear; web.scrollView.contentInsetAdjustmentBehavior = .never; web.scrollView.bounces = false
    web.allowsLinkPreview = false; web.navigationDelegate = self; web.uiDelegate = self
    view.addSubview(web); web.load(URLRequest(url: URL(string: "adslop://app/")!))
  }
  // iOS may take the page's memory while the app is in the background
  func webViewWebContentProcessDidTerminate(_ w: WKWebView) { w.load(URLRequest(url: URL(string: "adslop://app/")!)) }
  func webView(_ w: WKWebView, decidePolicyFor a: WKNavigationAction, decisionHandler: @escaping (WKNavigationActionPolicy) -> Void) {
    guard let u = a.request.url, ["http", "https"].contains(u.scheme ?? "") else { return decisionHandler(.allow) }
    if a.navigationType == .linkActivated { UIApplication.shared.open(u) }
    decisionHandler(.cancel)
  }
}

final class Files: NSObject, WKURLSchemeHandler {
  private let root = Bundle.main.resourceURL!.appendingPathComponent("www").standardizedFileURL
  private let work = DispatchQueue(label: "files", qos: .userInitiated, attributes: .concurrent)
  private var open = Set<ObjectIdentifier>()   // only touched on the main thread: a task that was stopped must not be answered
  static func file(_ u: URL) -> String {
    let p = u.path
    if p.isEmpty || p == "/" { return "index.html" }
    if p.hasPrefix("/p/") { return ((u.query ?? "").contains("feed=1") ? "feed/" : "p/") + p.dropFirst(3) + ".html" }
    return String(p.dropFirst())
  }
  func webView(_ w: WKWebView, stop t: WKURLSchemeTask) { open.remove(ObjectIdentifier(t)) }
  func webView(_ w: WKWebView, start t: WKURLSchemeTask) {
    let id = ObjectIdentifier(t), url = t.request.url!, range = t.request.value(forHTTPHeaderField: "Range"); open.insert(id)
    work.async { [root] in
      let f = root.appendingPathComponent(Files.file(url)).standardizedFileURL
      var code = 404, head = ["Content-Length": "0"], body = Data()
      if f.path.hasPrefix(root.path + "/"), let h = try? FileHandle(forReadingFrom: f), let end = try? h.seekToEnd() {
        let size = Int(end); var a = 0, b = size - 1; code = 200
        // films are only played when byte ranges are answered
        if let r = range, r.hasPrefix("bytes=") { let q = r.dropFirst(6).split(separator: "-", omittingEmptySubsequences: false); a = Int(q.first ?? "") ?? 0; if q.count > 1, let e = Int(q[1]) { b = min(e, b) }; code = a <= b ? 206 : 416 }
        if code != 416 { try? h.seek(toOffset: UInt64(a)); body = (try? h.read(upToCount: b - a + 1)) ?? Data() }
        head = ["Content-Type": UTType(filenameExtension: f.pathExtension)?.preferredMIMEType ?? "application/octet-stream", "Content-Length": "\(body.count)", "Accept-Ranges": "bytes", "Cache-Control": "no-store"]
        if ["html", "js"].contains(f.pathExtension) { head["Content-Type"]! += "; charset=utf-8" }
        if code == 206 { head["Content-Range"] = "bytes \(a)-\(b)/\(size)" }; try? h.close()
      }
      let answer = HTTPURLResponse(url: url, statusCode: code, httpVersion: "HTTP/1.1", headerFields: head)!
      DispatchQueue.main.async { guard self.open.remove(id) != nil else { return }; t.didReceive(answer); t.didReceive(body); t.didFinish() }
    }
  }
}
