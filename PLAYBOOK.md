# whatai.did — daily production playbook

> **PAUSED (owner decision, 2026-12-16).** The daily am/pm news runs are switched off. Data from 5-16 Dec:
> ~45 posts, 0 saves, 0 shares, 0 comments, Reels reach ~10, average watch 1-2 s. News rewrites compete with
> large AI news accounts and give no reason to share. The account now runs only the "Human or AI?" series
> (3 original Reels a week). If a daily run fires anyway, make and schedule nothing and report "paused".
> The rules below are kept for reference only.

Every scheduled run follows this file. Account: Instagram **@whatai.did** (English).
Promise: *AI news that matters to designers and marketers*, every morning and evening.

## Fixed IDs
- Buffer organization: `6ac6479e28d85680ea08ce93`
- Buffer channel (@whatai.did, Instagram Business): `6b0f41a48541f09ecb109247`
  Never post to any other channel (e.g. design_selected).
- Repo: `bugraadere-blip/whatai-did-assets` (public). Clone to `/home/claude/whatai-did-assets`.
- Timezone: Europe/Istanbul (+03:00).

## Mode
Read `config.json`. `"mode": "draft"` → create Buffer posts with `saveToDraft: true` (the owner approves them in Buffer).
`"mode": "auto"` → create them scheduled (`saveToDraft` false). Always `mode: customScheduled` with an explicit `dueAt`.

## Slots
| Slot | Run | Publishes | Format | Angle |
|---|---|---|---|---|
| am | ~06:40 | 08:00 post, 08:05 story (+ every other day: 12:30 deal post, 12:35 deal story) | **Kinetic reel** 15-22 s | Design-led: tools, UI/UX, product design |
| pm | ~16:40 | 18:00 post, 18:05 story | **Kinetic reel** 15-22 s, every day | Marketing-led: ads, growth, search, content |
| pm Friday | | | Carousel "Week in AI design & marketing" (5 stories, 1 per slide) | Recap (the only regular carousel besides deals) |

## Format policy (owner request, 2026-12-02)
The account is **reels-first and animation-heavy**: every am and pm main post is a kinetic-typography reel.
Carousels are used only for the Friday recap and deal posts. Never fall back to a static carousel for am/pm
just because it is easier; if a story has few facts, make a shorter reel (5 scenes) instead.

## Motion & variety rules (owner request, 2026-12-09)
The owner wants posts that look different from each other and feel more animated. Every am/pm reel must follow these:
- **Theme rotation** (`reel.theme`): am = `"light"`, pm = `"dark"`, Friday recap = `"ink"`. Never two posts in a row with the same theme.
- **Transition rotation** (`reel.transition`): cycle `whip` → `zoom` → `rise` → `mask`. Read the last entry in `posts/log.json` and use the next one.
- **At least 2 motion scenes per reel**, chosen to fit the story (docs at the top of `engine/kinetic.py`, references in `engine/examples/motion-*.json`):
  - `prompt` when the story is about a tool you can prompt (show a realistic prompt being typed and the UI building).
  - `chart` when the source has 2-4 comparable numbers (every value must be in the source).
  - `compare` for before/after, old vs new, AI draft vs fixed.
  - `phone` for app features, steps, or a 3-item checklist.
- At most 2 plain `words` scenes per reel. Keep 15-24 s total.
- Add `"theme"` and `"transition"` to the `posts/log.json` entry so the next run can rotate.
- Sample frames of every motion scene when checking the render (section 3).
- Hashtags: Instagram allows at most 5 per post. Use 3-5 (overrides the 8-10 below).

## Series days: "Human or AI?" (owner request, 2026-12-15)
The account runs a weekly blind-test series (one UI by a designer, one by an AI tool, viewers guess A or B; answer the next day).
It is produced and scheduled outside the daily runs.
- **pm run:** read `config.json` → `series.pm_skip_dates`. If today is listed, make and schedule nothing for pm (no reel, no story, no LinkedIn) and end the report with "pm skipped: series day".
- **Friday recap:** if Friday is a series day, make the recap in Saturday's pm run instead (18:00 Saturday).
- **am run and deals:** unchanged.
- Never reuse or reveal a series answer in a news post.

## Deals pillar (every am run)
Besides the main post, the **am** run also looks for ONE live deal on a tool designers/marketers use
(Adobe, Figma, Canva, Framer, Webflow, Midjourney, Runway, ElevenLabs, Notion, Jasper, Semrush, Buffer, Later, CapCut, Envato, Creative Market, UI kits, courses).
- Verify on the vendor's own page or 2+ deal sites that agree: discount, price, old price, end date, who qualifies.
- Skip if it ends in < 24 h, needs a code you can't confirm, or was posted already (check `posts/log.json`, slot "deal").
- **Cadence: every other day.** Make a deal post only if the latest entry with slot "deal" in `posts/log.json` is 2 or more days old. Otherwise skip the deals step.
- Format = third feed post of the day, in `posts/YYYY-MM-DD-deal/` (reference: `posts/2026-12-02-deal/spec.json`):
  - carousel: 1-3 `deal` slides (fields: label, ends, product, discount, price, was, body, fine) → a `point` slide "Who should grab it" (who benefits, who should skip, eligibility) → `cta` ("Never miss an *AI deal.*", sources).
  - `story` with `"kind": "deal"` for the strongest deal.
- Schedule the carousel at **12:30** and the story at **12:35** with `metadata.instagram.link` = the vendor's official pricing page (never an affiliate link unless config.json lists one).
- Caption: deal + price + who qualifies + end date + "Tag a designer who needs this 👇" + sources + hashtags.
- No verified deal found → skip and try again the next day.

### Special-days calendar (plan deals + themed posts around these)
| When | Moment | Content idea |
|---|---|---|
| Late Nov – early Dec | Black Friday / Cyber Monday | Deal roundups, "best AI design deals" carousel |
| Dec 10-31 | Year-end | "Top 10 AI design launches of the year", "Tools worth paying for in 2027" |
| Jan 1-15 | New year / new stack | "Build your 2027 AI design stack" carousel, annual-plan deals |
| Feb 14 | Valentine's | "Tools designers love" playful carousel |
| Mar-Jun | Adobe Summit, Google I/O, Figma Config, Apple WWDC, Cannes Lions | Same-day recap carousel + reel |
| Aug-Sep | Back to school | Student discounts (Adobe, Figma Education, Notion, Canva Education) |
| Oct-Nov | Adobe MAX, OpenAI DevDay, Product Hunt Golden Kitty | Launch recaps |

## Growth rules (apply to every post)
- Cover/first scene must create curiosity or a consequence in ≤ 10 words. Specific numbers beat adjectives.
- Every carousel ends with a save prompt; every caption ends with ONE question to drive comments.
- Name the brand in the caption (e.g. "Canva", "Figma") so the post is discoverable via search.
- Never fake urgency, never invent numbers, always state the source.
- Sponsored content (later): label it with Instagram's Paid partnership tool and #ad.

## Skills to use (when they are listed in the session)
Load each with the Skill tool at the step where it helps; if a skill is not available, continue without it.
- Writing the cover / first reel scene: `social-media-skills:hook-writer`
- Carousel structure: `social-media-skills:carousel-writer`; reel script: `social-media-skills:reels-script`
- Caption: `social-media-skills:caption-writer` + `social-media-skills:instagram-seo` (keyword-first first line, 3-5 topic hashtags + niche tags)
- Fact-checking numbers before publishing: `social-media-skills:content-research-and-sourcing`
- Deal posts and special days: `social-media-skills:seasonal-and-moment-marketing`
- Weekly report: `social-media-skills:analytics-and-reporting`, `marketing:performance-report`; Instagram data via `supermetrics-marketing:instagram` (follower growth, demographics, best time to post, competitor benchmarks on the accounts in the strategy doc) once Supermetrics is connected.
The skills inform the writing; the output format is still the spec.json + render engine described below.

## 1. Find the story
1. Search the web for the last 24-36 h: Figma, Adobe (Firefly, Express, GenStudio), Canva, Framer, Webflow, Google (Gemini, Ads, Search), Meta (Advantage+, Llama), OpenAI, Anthropic, Midjourney, Runway, ElevenLabs, TikTok/Instagram features, plus TLDR Design, The Rundown, Product Hunt.
2. Read `posts/log.json`; never repeat a story already covered.
3. Pick ONE story that passes at least one: changes a design/marketing tool; something the reader can try today; a big model/company move that shifts the industry.
4. Open the source page (WebFetch). Every number and claim must come from it. No rumors. If nothing solid, use a "Try this" tutorial on a recent feature instead.

## 2. Write the spec
Create `posts/YYYY-MM-DD-{am|pm}/spec.json` (see `posts/2026-12-02-am/spec.json` and `-pm/spec.json` as the reference examples).
- Slide kinds: `cover`, `point`, `stat`, `take`, `steps`, `cta`. Markup: `*coral*`, `_cyan_`, `**bold**`.
- Carousel shape: cover (hook) → what happened → stat (if a real number exists) → designer's take and/or marketer's take → try this (3 concrete steps) → cta (with `source`).
- Cover hook: max ~10 words, concrete, curiosity or consequence. No "revolutionary", no hype.
- Reel (kinetic, the default; reference: `engine/examples/kinetic-reel.json`, docs at the top of `engine/kinetic.py`):
  5-7 scenes, 15-22 s total, one idea per scene. Scene types: `hook` → `words` → `stat` (one per real number; `value` like "+68%", "500K", "2x", counts up) → `list` (2-3 short items, ≤ 40 chars each) → `cta` (the comment question; `button` "Follow @whatai.did").
  - Hook ≤ 8 words, use `\n` to control line breaks so each line is 1-3 words. Leave `dur` out: it is timed from the word count.
  - Words pop in one by one, so keep `words` scenes ≤ 12 words. Markup per word: `*coral*`, `_cyan_`, `**boxed**` (max 1-2 highlights per scene).
  - Every number shown on screen must be in the source; `stat` labels say what the number measures.
  - The old static-card reel is still available with `"style": "classic"` in `reel`; do not use it for new posts.
- `story`: kicker, title (≤ 10 words), sub.
- Caption: hook line + 2-4 short lines/bullets + a question to drive comments + `Source: X (date)` + 3-5 hashtags (Instagram's limit is 5): 2-3 niche tags (#AIdesign #UXdesign #AImarketing) + 1-2 topic tags.

## 3. Render and check
`python3 engine/render.py posts/<dir>/spec.json` → slide-XX.png (1080x1350), story.png (1080x1920), reel.mp4 + reel-cover.jpg.
Then LOOK at every output (make a contact sheet with PIL and Read it). For reels sample ~10 frames with ffmpeg, including the last 0.3 s of each scene (all words visible), and Read `reel-cover.jpg` (the fully built hook).
Fix overflow, awkward line breaks, words cut at the edge, typos, empty-looking frames; re-render. A kinetic reel takes ~2 min to render.

## 4. Publish files
Append to `posts/log.json`: `{"date","slot","title","source_url","format"}`. Commit and push to `main` (`git -c push.negotiate=true push`). Note the commit SHA.
URLs, pinned to that SHA:
- images: `https://raw.githubusercontent.com/bugraadere-blip/whatai-did-assets/<sha>/posts/<dir>/<file>`
- videos: `https://cdn.jsdelivr.net/gh/bugraadere-blip/whatai-did-assets@<sha>/posts/<dir>/reel.mp4`

## 5. Schedule in Buffer (create_post)
- Carousel: images in order, each with altText; `metadata.instagram = {type: "post", shouldShareToFeed: true}`; text = caption; dueAt 08:00 or 18:00.
- Reel: one video asset (`thumbnailOffset` ≈ 1200), `{type: "reel", shouldShareToFeed: true}`.
- Story: story.png, `{type: "story", shouldShareToFeed: false}`, dueAt 5 minutes after the post.
- `schedulingType: "automatic"`. If the slot time has already passed, use the next free 30-minute mark.

## 5b. LinkedIn (same slots, same content, LinkedIn-native copy)
Channel: LinkedIn **Page** "What AI Did" — Buffer channel `6b0f4d278541f09ecb115df2`. Never post to any personal LinkedIn profile.
- Reel → the same reel.mp4 as a `video` asset (jsDelivr URL), same dueAt. This is now the normal am/pm case.
- Carousel → `carousel.pdf` (render.py makes it) as a `document` asset: url = jsDelivr URL of the PDF (pinned SHA), title = the hook, thumbnailUrl = raw URL of slide-01.png. Same dueAt as the Instagram post.
- Deal post → its carousel.pdf as a document, 12:30.
- No stories on LinkedIn.
- Copy: rewrite for LinkedIn, do not paste the Instagram caption. First line ≤ 140 chars that works before "see more"; short paragraphs; "What it means" bullets for designers/marketers; end with a question; `Source: X (date)`; 3-5 hashtags only; no emoji walls.
- LinkedIn post count does not change the cadence: Instagram + LinkedIn go out at the same times.
- Buffer free plan holds at most 10 scheduled posts at once: schedule only today's slots.

## 6. Report
End with a short summary (Turkish): story chosen, source, format, Buffer status (draft/scheduled), anything that failed.
