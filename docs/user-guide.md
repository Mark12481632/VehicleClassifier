# Try a photo

1. [Start the app](../README.md) on your Mac and open [VehicleClassifier](http://127.0.0.1:5057) in Safari.
2. Click **Choose photo** or drag one photo into the dashed area. Selecting a file uploads it immediately to the Mac.
3. Check the preview. **Simulated guess** shows Bus or Lorry. A score of 85% is a random example. It tells you nothing about accuracy.
4. Click **Try another photo** to clear the preview. The same photo can produce different answers.

## iPhone and iPad

The normal address works only on your Mac. To test on your own trusted Wi-Fi, connect both devices to it. Find the Mac’s IP address in System Settings → Wi-Fi → Details → TCP/IP. Stop the server and restart it with your actual address in place of the example.

```sh
python -m flask run --host 192.168.1.23 --port 5057
```

Open http://192.168.1.23:5057 in Safari using that same address. Tap **Choose photo** and select Photo Library. Anyone who can reach that address can use the demo. Traffic is unencrypted. Use non-sensitive photos and stop the server when finished.

## Troubleshooting

- Use JPEG, PNG, WebP or HEIC up to 10 MB and 25 megapixels. Resize large camera originals or export a smaller JPEG.
- If upload fails, check the server is running and JavaScript is enabled. Retry with one file.
- The app keeps no photo library. The preview stays on screen until you clear it or reload.
