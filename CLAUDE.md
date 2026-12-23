# אדוני המלחמות (warlords)

Hebrew, right-to-left web app for a group of friends: weekly shifts, who is free, meetups and trips, gear, cars, map links, separate communities. Live at https://kfirm14.github.io/warlords/ (GitHub Pages, branch `main`, root). The owner is not a programmer and works from an iPhone: answer him in simple Hebrew.

## Files
- `index.html`, `version.txt`: built output that the site serves. Never edit by hand.
- `dev/src.html`: the whole app (markup, styles, logic). Edit this.
- `dev/adapter.js`: Firestore connection, communities, first-time setup screen. Exposes `window.claude.use('db'|'user'|'assets')` and `window.SITE`.
- `dev/build.py`: bundles both into `index.html` and stamps `version.txt`; open pages use it to refresh themselves.

## Change and release
    cd dev && npm install && python3 build.py
    python3 test_ui.py && python3 test_guest.py && python3 test_firestore.py && python3 test_update.py   # needs Playwright and Pillow
    cp index.html version.txt .. && cd .. && git add -A && git commit && git push origin HEAD:main
Pages takes a minute or two to deploy.

## Rules to keep
- This repository is public. Never commit a community link, a group id, or anyone's data. The part of a link after `#` is that community's key.
- Data lives at `groups/{32-char id}/{collection}/{doc}`: `members`, `weeks`, `meets`, `rsvps`, `photos`, `meta`, `polls`. The Firestore rules (text in `adapter.js`) allow access only to someone who knows the id. Do not loosen them to a recursive wildcard: that would allow listing groups.
- Event links (`#...|e`) open one event only. A shared event moves to its own group (`meets/X.room` holds that group's id); `adapter.js` merges it back for the community. A guest's device must never receive the community id, and data from such a group must pass through the `clean*` functions. Never put a community link in an event's share text.
- Start links (`project|key|new`) let anyone open a new, separate community on the same database. They must never carry a community id.
- `polls` holds open date votes; closing one writes `meets/{same id}` and deletes the poll. A poll with a `meet` field belongs to an existing event: closing it moves that event and resets answers to match the votes. `lodgeOn` turns on the lodging vote for any event type. `placeOn` opens a vote between the places in `spots`; closing it writes the winner to `place`. Statistics count past meetups by who marked "yes".
- Existing data must keep loading after every change; add fields with defaults, do not rename them.
- Shifts: morning 07-15, evening 15-23, night 23-07. A week with no `weeks` document means "not updated yet", not "free".
- Look: white ground with turquoise, dark teal text, and friendly blue, yellow and peach tiles; no pink. Marked shifts are red. The app opens on a home screen of four large tiles; the bottom tabs stay. Gear lists start empty; ready items are only suggestions.
- Escape every value from the database with `esc()`.
