import Foundation
// Le nom anglais de chaque langue, exactement comme l'app le donne au prompt (ScaniPipelineService.swift l. 2612).
let codes = ["ar", "bg", "bn", "ca", "cs", "da", "de", "el", "en", "es", "fi", "fr", "gu", "he", "hi", "hr", "hu", "id",
             "it", "ja", "kk", "kn", "ko", "lt", "ml", "mr", "ms", "my", "nb", "ne", "nl", "or", "pa", "pl", "pt-BR",
             "pt-PT", "ro", "ru", "sk", "sl", "sv", "ta", "te", "th", "tr", "uk", "ur", "vi", "zh-Hans", "zh-Hant"]
var d: [String: String] = [:]
for c in codes { d[c] = Locale(identifier: "en").localizedString(forIdentifier: c) ?? "English" }
let data = try! JSONSerialization.data(withJSONObject: d, options: [.sortedKeys])
print(String(data: data, encoding: .utf8)!)
