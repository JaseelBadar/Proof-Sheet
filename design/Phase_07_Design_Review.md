# Proof Sheet · Phase 07 design review

## Verdict

**Heavily redesign the system. Lead with Last Stub.** The Phase 06 entry solves the planning problem, but I would pass it over for first place. Its most distinctive decision is the fixed location of the next action while time disappears. That relationship earns another edition.

I reviewed the deployed companion, its source, both approved 1179 × 2556 PNGs, the simulated devices and their comparison board. The review branch starts at `e7bac9d`. The release record identifies the deployed companion at `77b2bd7`. [Phase 06 preview](https://377c7471.proof-sheet.pages.dev)

| Element | Judgment |
| --- | --- |
| Wallpaper | The one-day red numeral survives a glance. The full five-day bar resembles an underline. On the last day the empty bed has only 1.11:1 contrast against the sheet. A viewer can easily miss four missing divisions. |
| Typography | Newsreader gives the 05 a beautiful inside curve. Its finer strokes at the clock-adjacent scale, the split “days left / as of” block, and the many small monospaced dates ask for sustained reading. The supporting workback underneath the next action adds a fourth reading task. |
| Color and material | The red count has 6.07:1 nominal contrast against the stock. The readability problem is the disappearing track. The seeded texture is subtle at native size. The plain beige site surrounding another beige simulation turns that subtlety into a single undifferentiated surface. |
| Site hierarchy | In the deployed 1440-pixel view, an enormous masthead and a second red countdown occupy the left half. The same count appears on the phone at right. Their calendar values can disagree because only one counts live. The two edition downloads sit in a separate list from the selection buttons. |
| Interaction | Edition loading already guards against stale requests and the clock handles expiry. The visual reward for switching editions is small. Widgets, notifications and housing are fused into one PNG, so visitors cannot see how each affects the art. |
| Emotion and originality | The visual language suggests a carefully typeset private workback. That is appropriate for the archive. The challenge needs a more immediate sense of the day running out. Large literary serif, micro-mono labels, fine rules and oatmeal stock together read as familiar “premium editorial” styling. |
| Memorability | A judge might recall the large red 01. Asking them to recall what changed between day five and day one is a much harder test. |

## Two directions

### Last Stub · selected

A deadline behaves like a dated tear-off ticket. Time can take material away. The commitment stays printed on the part the owner keeps.

| Decision | Specification |
| --- | --- |
| Visual signature | Five dated counterfoils form one edge. In the final edition four have been torn away. One coral tab hangs from the left, bearing the submission date. Paper teeth expose the cut. The silhouette changes even in monochrome. |
| Type | Barlow Condensed Bold at 135 design units for the numeral. The narrow bowls leave room for a plain-language unit. Barlow also sets the close and action. IBM Plex Mono Medium handles dates and small imprints. The companion reserves condensed type for names and headings and uses system UI text for instructions. |
| Day | Cobalt field `#293FA1`, yellow stock `#FFE071`, ink `#191C32`, ordinary tabs `#F8E7A1`, coral Submit tab `#FF7953`, cut-edge shadow `#182969`. Bold legibility comes from dark ink against the ticket. |
| Night | Field `#11162E`, blue-black stock `#343951`, pale ink `#FFF0C2`, ordinary tabs `#494F6B`, peach Submit tab `#FF9C78`, shadow `#090C19`. The large bright yellow area recedes while the remaining tab keeps its distinction. Submit-tab lettering uses `#221C30` on both stocks. Site surfaces follow the OS. The actual file's stock is an explicit print choice. |
| Countdown and action | The five tabs read 23, 22, 21, 20, 19 November. Days come off from the right. The five daily snapshots contain 05, 04, 03, 02 and 01. The warm tab always carries the verb SUBMIT and the date 23 NOV. Its color gains prominence as the ordinary tabs disappear. “Entry closes” has its own row. The next action has a verb, a due date and a fixed baseline above the tear. Later planning steps come off the wallpaper. |
| iPhone | Use a 393 × 852 base and a 1179 × 2556 export. Ticket starts at y250 and its last cut edge ends around y536. The top stays open for the Island, clock and a widget row. Lower-field space receives a stack and shortcuts. All OS furniture belongs to the simulator. |
| Android | Use a separate 1080 × 2400 plate. On the 393-unit-wide grid its top moves to y266. Centered punch-hole and left-aligned clock in the simulation. A notification changes the modeled clock to compact and occupies the upper field. The two main surfaces also offer candidates for wallpaper-derived clock accents. Pixel allows clock-size and color choices. |
| Companion | Follow the current dated edition. Offer a five-stop selector and hold a manually selected edition until the viewer resumes the countdown. Keep the device in the center of the work area, with one inspector for edition, stock, device, notifications and download. The small-screen edition switch sits beside the proof. A compact live clock beside the title counts days, hours, minutes and seconds to the official close. |
| Motion and restraint | Change the drawing when its preview has decoded. Hold the selected download and metadata together. A 140 ms switch movement gives feedback on notifications. Reduced-motion mode removes it. A physical tear animation would imply that touching a static file advances time. |
| Recall test | “The wallpaper with one orange tab left.” A judge can identify the final edition before reading its numeral. No decorative serial, fictitious barcode, countdown animation or borrowed industrial branding is needed. |

### Umbra

A five-day interval becomes a disc of light. A hard occluding edge passes across it. The countdown is visible as a changing area, giving the final day the character of a narrow window of light. This is the quieter alternative for a dark room.

| Decision | Specification |
| --- | --- |
| Visual signature | A precise circular aperture with an illuminated fraction of 5/5 or 1/5. Place the boundary at the circular-segment area for 20% in the final print. Keep the unlit circumference visible and set the day count beside it. A real quantity determines the geometry. |
| Type | Overpass SemiBold lining figures and Overpass Medium action text. The open counters and blunt terminals read at low brightness. Use IBM Plex Mono Medium exclusively for the cutoff and timestamp. |
| Day | Ice field `#E6F0F1`, dark ink `#142D3C`, lit aperture `#16717D`, shadow `#A4BCC0`. Separate the shadow perimeter from the field with `#52727A`. |
| Night | Deep marine `#0B1925`, lit aperture `#A6DED0`, shadow `#273D4A`, text `#E5F1ED`, secondary text `#AEC1C6`. Keep the absolute illuminated area small. A hard edge keeps meaning at low brightness. |
| Countdown and action | The disc occupies the left half of the middle band. The numeric day count occupies the right, followed by the official close. A single verb line and its due time sit below both at the same y-position in each edition. |
| iPhone | Protect the upper 30% for Island, date, clock and one widget row. Limit the disc, numeral and action to the next 31%. Reserve the rest for a stack, shortcuts and swipe handle. Check centered crop against the perimeter of the disc. |
| Android | Use a separately composed 20:9 export. Lower the aperture below a compact clock and a centered punch-hole. Keep the action above the lower stack in the compact view. Stress the full-list view separately and expose the compact-clock setup in the guide. |
| Companion and motion | Present a single instrument view. Selecting 05 or 01 sweeps one straight edge to its new position in 180 ms, then updates the dated action. Reduced motion swaps between the two endpoints. Show the same empty and populated system overlays as the downloadable proof. |
| Recall test and risk | A judge can recall the remaining sliver. In isolation it may suggest a moon phase or the weather. The numeral and unit carry additional explanatory weight. A perfectly flat disc and a single moving edge would discipline the familiar atmospheric imagery. |

## Why Last Stub wins the review

A dated tab has an established meaning. One hanging tab and a jagged edge read as the last piece of something used up. The word “submit” sits on the surviving ticket, so the design becomes more urgent without moving the instruction. This is the strongest answer to the brief's three-second identification problem. The concept also tolerates static PNG delivery, independent OS clock styling and different device proportions. The technology matters where it helps the owner judge fit and select a real file.

## Production and evaluation

The candidate lives in `wallpaper/last-stub/`. Run `python wallpaper/last-stub/render.py` with Pillow installed to regenerate all twenty native PNGs and their smaller WebP previews. The renderer reads the approved edition data and reuses its embedded sRGB profile. The new work has its own output directories. Each dated print is issued at 13:29 IST from November 19 to 23. Owners change an installed PNG by installing the next print. The actual live countdown remains separate.

Day ticket ink measures **12.89:1** against nominal stock. Night measures **10.00:1**. Submit-tab lettering measures **6.35:1** and **8.05:1**. These are sRGB luminance calculations. Glare, OLED dimming, hardware wallpaper darkening and altered clock styles require an installed check.

The simulated fit envelope covers a regular iPhone clock and one widget row, plus a representative Android clock with compact notification treatment. The release checks project a centered 4% crop and Android ratios of 19.5:9, 20:9 and 21:9. A large dynamic clock, a lengthy expanded list, an extreme crop or a vendor-specific notification layout can cover the ticket.

On a physical iPhone and Android, install the final-day print and capture it in normal and low brightness, first with the usual clock and then with notifications expanded. Ask a fresh viewer for time left, official close and next action within five seconds. Ask what the single attached tab means afterward. A failure on the deadline or action should send the composition back to the grid before contest submission.

[Apple Lock Screen customization](https://support.apple.com/guide/iphone/create-a-custom-lock-screen-iph4d0e6c351/ios) · [Pixel Lock Screen customization](https://support.google.com/pixelphone/answer/16520562) · [Barlow source and license](https://github.com/jpt/barlow)
