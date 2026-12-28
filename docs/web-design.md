# Web design

The single page takes one photo from selection to result. A road icon, bus and lorry illustration identify the two choices. The ResNet-18 badge and two-class limitation stay visible in both states.

| State | What the user sees | Next action |
| --- | --- | --- |
| Ready | Dashed drop area, file types and size limit | Choose or drop one photo |
| Uploading | Classifying text and disabled button | Wait for the response |
| Result | Uncropped preview, predicted label, percentage and meter | Try another photo |
| Error | Message below the picker | Check the file, server or model and retry |

The layout uses a 940px maximum width. At 720px and below the illustration moves below the heading and the result moves below the preview. A native button supports the keyboard and touch. Focus follows the next available action. Errors use a status region. Text accompanies colour cues.

Edit the layout in templates/index.html, styling in static/style.css and interactions in static/app.js. The original road illustration lives in static/road.svg. All assets load locally.
