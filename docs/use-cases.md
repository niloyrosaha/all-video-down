# Namao: Use cases

```mermaid
flowchart LR
  C((Creator)) --> U1[UC-001 Save a video] & U2[UC-002 Save from the extension] & U3[UC-003 Get the extension]
  R((Rights owner)) --> U4[UC-004 Ask for a block]
  O((Operator)) --> U5[UC-005 Handle a report] & U6[UC-006 Pause the service]
```

**UC-001 Save a video** · Creator · FR-LINK-001..006, FR-DL-001..006
1. Pastes a link. 2. Sees the video and its qualities. 3. Starts the download. 4. Sees place in line, then progress. 5. Saves the file.
- 1a Unsupported link: told which sites work. 2a Private, live, missing or too long: told why; private links point to UC help for own videos. 4a Queue full: told to try again soon. 4b Fails: told the reason, can retry. 5a Over 1 hour later: told to download again.

**UC-002 Save from the extension** · Creator · FR-EXT-001, FR-EXT-002
1. Opens a video page. 2. Clicks the button or right-clicks a link. 3. Namao opens with the video found.
- 2a Not a single video: a help page explains.

**UC-003 Get the extension** · Creator · FR-EXT-003, FR-EXT-004
1. Opens the extension page; their browser is listed first. 2. Goes to the store.
- 2a Store not live yet: "coming soon", with manual installation steps.

**UC-004 Ask for a block** · Rights owner · FR-REP-001
1. Opens the report page, fills it in, gets a number. 1a Bad details: told what to fix.

**UC-005 Handle a report** · Operator · FR-OPS-001, FR-REP-002
1. Lists reports. 2. Accepts one; the video is refused everywhere. 2a Rejects it.

**UC-006 Pause the service** · Operator · FR-OPS-002, FR-OPS-003
1. Pauses one platform or everything; visitors see a clear message. 2. Resumes.
