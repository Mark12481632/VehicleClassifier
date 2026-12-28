# Try a photo

1. [Start the app](../README.md) on your Mac and open [VehicleClassifier](http://127.0.0.1:5057) in Safari.
2. Click **Choose photo** or drag one photo into the dashed area. Selecting a file uploads it immediately to the Mac.
3. Check the preview. **Prediction** shows Bus or Lorry. If you see Bus at 85%, the model assigns 85% probability to Bus and 15% to Lorry. Use a clear photo of one vehicle. A score near 50% means the choice is uncertain. Other subjects can receive misleadingly high scores.
4. Click **Try another photo** to clear the preview.

## iPhone and iPad

The normal address works only on your Mac. To test on your own trusted Wi-Fi, connect both devices to it. Find the Mac’s IP address in System Settings → Wi-Fi → Details → TCP/IP. Stop the server and restart it with your actual address in place of the example.

```sh
python -m flask run --host 192.168.1.23 --port 5057
```

Open http://192.168.1.23:5057 in Safari using that same address. Tap **Choose photo** and select Photo Library. Anyone who can reach that address can use the app. Traffic is unencrypted. Use non-sensitive photos and stop the server when finished.

## Troubleshooting

- If you see “Model unavailable”, check the [model setup](../README.md) and restart the server.

- Use JPEG, PNG, WebP or HEIC up to 10 MB and 25 megapixels. Resize large camera originals or export a smaller JPEG.
- If upload fails, check the server is running and JavaScript is enabled. Retry with one file.
- The app keeps no photo library. The preview stays on screen until you clear it or reload.
