// App Store Connect API: an ES256 JWT via CryptoKit, no dependencies.
// Run: swift jwt.swift  → prints the token to stdout (valid for 20 minutes).
//
// Everything sensitive comes from the environment; no keys live in the repo:
//   export ASC_KEY_ID=ABCDE12345                 # Key ID from ASC → Users and Access → Integrations
//   export ASC_ISSUER_ID=00000000-0000-0000-0000-000000000000
//   export ASC_PRIVATE_KEY=/secure/path/AuthKey_ABCDE12345.p8
//
// Apple hands over the .p8 once. Keep it outside the repo, chmod 600.
//
// stdout is a live credential with full access to your ASC account for the next
// 20 minutes. Pipe it into a variable, never into a file, a log, or a bug report.

import Foundation
import CryptoKit

func env(_ name: String) -> String {
    guard let value = ProcessInfo.processInfo.environment[name], !value.isEmpty else {
        FileHandle.standardError.write(Data("jwt.swift: \(name) is not set\n".utf8))
        exit(1)
    }
    return value
}

let kid = env("ASC_KEY_ID")
let iss = env("ASC_ISSUER_ID")
let keyPath = NSString(string: env("ASC_PRIVATE_KEY")).expandingTildeInPath

guard let pem = try? String(contentsOfFile: keyPath, encoding: .utf8) else {
    FileHandle.standardError.write(Data("jwt.swift: cannot read key at \(keyPath)\n".utf8))
    exit(1)
}

func b64url(_ d: Data) -> String {
    d.base64EncodedString()
        .replacingOccurrences(of: "+", with: "-")
        .replacingOccurrences(of: "/", with: "_")
        .replacingOccurrences(of: "=", with: "")
}

let now = Int(Date().timeIntervalSince1970)
let header = #"{"alg":"ES256","kid":"\#(kid)","typ":"JWT"}"#
let payload = #"{"iss":"\#(iss)","iat":\#(now),"exp":\#(now + 1200),"aud":"appstoreconnect-v1"}"#
let signingInput = b64url(Data(header.utf8)) + "." + b64url(Data(payload.utf8))

do {
    let key = try P256.Signing.PrivateKey(pemRepresentation: pem)
    let sig = try key.signature(for: Data(signingInput.utf8))
    print(signingInput + "." + b64url(sig.rawRepresentation))
} catch {
    FileHandle.standardError.write(Data("jwt.swift: signing failed: \(error)\n".utf8))
    exit(1)
}
