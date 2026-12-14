# PLATFORMS: one short, three platforms

Every short in this batch is one 9:16 mp4, 8-19 seconds, with Arabic captions burned in. The same
file goes to YouTube Shorts, TikTok and Instagram Reels with no re-render, no re-cut and no second
export. What changes is the text around it: the title and description on YouTube, the caption and
hashtags on TikTok and Instagram.

Nothing in this handoff publishes anything. No upload, no API call, no scheduling on any of the
three. The layer writes the text as a file per short; a human pastes it when the short is posted.

## The numbers

| | YouTube Shorts | TikTok | Instagram Reels |
|---|---|---|---|
| Field the viewer sees first | title, 100 characters max | caption, 2,200 characters max | caption, 2,200 characters max |
| Longer field | description, 5,000 characters max | none, the caption is the whole text | none, the caption is the whole text |
| Separate title | yes | no | no |
| Hashtags | in the description, up to 60. Over 60 and YouTube ignores all of them. Up to 3 show next to the title | inside the caption, so they count against the 2,200 | inside the caption, at most 5 per post or Reel |
| `#shorts` | YouTube convention, the engine adds it | never | never |
| Format | 9:16, well inside the Shorts limit | 9:16, well inside the upload limit | 9:16, well inside the Reels limit |

TikTok's and Instagram's caption numbers come from their publishing API references, the strictest
figure each of them publishes. YouTube's title and description numbers come from YouTube's upload
help page. Instagram lowered hashtags from 30 to 5 in December 2025 and Meta's API reference still
prints 30, so write to 5.

## YouTube Shorts

- **Title.** The engine rewrites the working title with `format_v12_title` to
  `#lead_tag <title> #shorts`. That whole string has to fit 100 characters, so the Arabic working
  title stays short enough to leave room for the tag and the suffix.
- **Description.** The episode's `description`, one or two Arabic lines plus its hashtags. The
  first line is what a viewer sees before tapping "more", so the hook line goes first and the
  hashtags go last.
- **Tags field.** Marginal on YouTube; the platform says tags matter mainly for common
  misspellings. Fill it, do not optimise it.
- **Pinned comment.** The episode's `pinned_comment`, the binary loop question.

## TikTok

- **One caption, no title.** The caption is the only text field. 2,200 characters is the ceiling,
  and a good short uses under 300.
- **The first line is the hook.** It is all that shows before the caption folds. Use the sharpest
  clause of the short's own hook, the same one beat 1 carries.
- **Hashtags.** Three to five, at the end, on their own line, Arabic first. They count against the
  2,200. No `#shorts`, and no `#fyp`, `#foryou` or `#viral`: they add nothing and read as filler.
- **Wording.** Write it as speech. The TikTok caption is read like a line from the video, not like
  a YouTube description. Same idea as the YouTube copy, different words.
- **Sound, check with the owner.** If the account is a TikTok business account, its music rules
  are narrower than the general app's. Confirm the licensed bed in `channel.gazibeya.json` is
  cleared for TikTok before the first post.

## Instagram Reels

- **One caption, no title.** 2,200 characters is the ceiling, and a good Reel uses under 300.
- **The first line is the hook.** It is what shows before the caption folds.
- **Hashtags.** At most 5 per post or Reel. Three is enough. Same line, own line, Arabic first. No
  `#shorts`.
- **Wording.** Slightly more descriptive than TikTok: one line of hook, one line of context from
  beats 2 and 3, then the hashtags. Still not the YouTube description pasted.
- **Cover.** The `_tn.png` the layer produces can be uploaded as the Reel cover.

## The captions file

One per short: `output/<id>_<slug>.captions.json`. SPEC.md §5.1 has the exact shape and field
rules. It carries the YouTube title, description, tags and pinned comment, and the TikTok and
Instagram caption with its hashtag list and character count. It is written by the generation
layer, next to the mp4, and nothing reads it back. A human copies the text into each platform.

## Same on all three

- One mp4, one render, one caption burn-in, one palette. Nothing is re-exported per platform.
- One idea per short, taken from that short's own moment in the course. Three platforms means
  three places to look like a template farm, so this matters more, not less.
- Hashtags on their own line at the end, Arabic before Latin. A mixed line of right-to-left text
  and Latin hashtags reorders itself on screen; keeping the tags on a separate line avoids it.

## Risk, once, per platform

YouTube renamed its "repetitious content" policy to "inauthentic content" in July 2025 and it
covers mass-produced, templated uploads. Ninety shorts from one template is the shape it targets.

TikTok polices the same thing under "Unoriginal Content and Intellectual Property Rights" in its
Community Guidelines: content you did not create or have no right to share, and reused material
with nothing new added, is not eligible for the For You feed. Reposting your own identical video
is not banned, but an unchanged copy is the weakest version of a post.

Instagram applies its Recommendations Guidelines to anything shown to people who do not follow
the account, and unoriginal or repetitive content is what those guidelines are aimed at. The same
account posting near-identical posts repeatedly is the pattern they penalise.

What that means here: every short carries its own argument from its own moment, and the three
platform captions for one short are written separately rather than pasted three times. If two
scripts come out interchangeable, rewrite one.

## Sources, read 14 December 2026

- YouTube title 100 characters, description 5,000 characters:
  https://support.google.com/youtube/answer/57407
- YouTube hashtags, 60 cap, up to 3 shown by the title:
  https://support.google.com/youtube/answer/6390658
- YouTube inauthentic content, the July 2025 rename:
  https://support.google.com/youtube/answer/1311392
- TikTok caption 2,200 characters, from the Content Posting API reference:
  https://developers.tiktok.com/doc/content-posting-api-reference-direct-post
- TikTok Community Guidelines, Integrity and Authenticity:
  https://www.tiktok.com/safety/en/policies-and-engagement/integrity-authenticity
- Instagram caption 2,200 characters and 30 hashtags, from Meta's media publishing reference:
  https://developers.facebook.com/docs/instagram-platform/instagram-graph-api/reference/ig-user/media
- Instagram's 5-hashtag limit, announced December 2025:
  https://www.socialmediatoday.com/news/instagram-implements-new-limits-on-hashtag-use/808309/
- Instagram Recommendations Guidelines, in Instagram's Help Center under Account Status.

These numbers change without notice. Nothing here publishes, so nothing breaks if one moves, but
re-read the first two lines of this file before the first real post.
