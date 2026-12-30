// thumbnail.swift - ask macOS for the Quick Look picture of a file, the way
// the Finder does, and print the colour in its middle:  thumbnail FILE
// (test_quicklook.py uses it; an icon alone does not count as a picture)
import AppKit
import QuickLookThumbnailing

let request = QLThumbnailGenerator.Request(
    fileAt: URL(fileURLWithPath: CommandLine.arguments[1]),
    size: CGSize(width: 256, height: 256), scale: 1,
    representationTypes: .thumbnail)
QLThumbnailGenerator.shared.generateBestRepresentation(for: request) { picture, error in
    guard let image = picture?.cgImage else {
        print("no picture: \(error?.localizedDescription ?? "unknown")")
        exit(1)
    }
    let bitmap = NSBitmapImageRep(cgImage: image)
    let color = bitmap.colorAt(x: bitmap.pixelsWide / 2, y: bitmap.pixelsHigh / 2)!
    print("picture \(Int(color.redComponent * 255)) "
          + "\(Int(color.greenComponent * 255)) \(Int(color.blueComponent * 255))")
    exit(0)
}
DispatchQueue.main.asyncAfter(deadline: .now() + 30) {
    print("no picture: macOS did not answer")
    exit(1)
}
RunLoop.main.run()
