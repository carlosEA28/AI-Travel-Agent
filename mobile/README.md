# Route — AI Travel Agent

Route helps travelers compare destinations, build an itinerary and see how a change affects their budget. This directory contains the interactive **Living Line** prototype, the [design documentation](design/README.md) and the Expo mobile project. Run the commands below from `mobile/`.

## Run the interactive prototype

Open [design/prototype/index.html](design/prototype/index.html) directly in a browser. Fonts, images and sample data are embedded for offline use. Voice input is simulated. The prototype runs without a microphone, API keys or a backend.

For a local preview, use Python 3.

```sh
python3 -m http.server 4186 --bind 127.0.0.1 --directory design/prototype
```

- [Open the prototype](http://127.0.0.1:4186/index.html)
- [Explore all eight screens](http://127.0.0.1:4186/index.html#gallery)
- [View the screenshots](design/prototype/preview.png)

The reference viewport is 390 × 844. The demo uses US English and Brazilian reais (BRL). Each gallery frame has its own state. Stay in one frame to follow a trip and reload to reset it.

### Try the main flow

1. Tap **Speak**, then **Stop** to review the simulated request. Tap **Send**.
2. Choose **São Paulo** as the departure city and **4 days, flexible dates** for the trip. Review the details and tap **Compare destinations**.
3. Select **Plan my trip to Recife**. Open **Budget** and tap **Find savings**.
4. Drag the review sheet down to keep the original walk, or tap **Apply change** to visit the museum. The estimate drops from R$ 4,240 to R$ 4,160.
5. Tap **Undo change** to restore the original plan. Open **Trips** and tap **Resume itinerary**.

To start with fewer details, type “Plan a 4-day trip” and follow the assistant’s questions. The prototype respects the system motion preference. You can also turn on **Reduce motion** in **Preferences**.

## Run the Expo app

Install Node.js and npm, then run the following commands in `mobile/`.

```sh
npm ci
npm start
```

Use the Expo terminal menu to select a device or run `npm run android`, `npm run ios` (macOS with Xcode), or `npm run web`. The HTML design preview runs independently from Expo.

## Check the mobile project

```sh
npm run lint
npx tsc --noEmit
```
