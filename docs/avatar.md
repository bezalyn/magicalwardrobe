# The avatar

An original character in a painted animation style, with the owner's build and hair and an invented face. Her photos were used only for reference and are not in this repo. Don't add them, and don't turn the avatar into an existing character.

- `js/avatar.js` is a small WebGL viewer with no libraries. It draws on one hidden canvas and copies the result, so many outfits can show at once. Without WebGL the app shows flat pictures instead.
- `js/models.js` lists the 3D file for each piece in `js/closet.js`, which pieces have a separate back picture, and stock shapes for pieces added in the app.
- `models/NAME.bin`: 16-byte header (`MWR1`, vertex count, triangle count, flags), then positions (int16 x4, times 32), normals (int8 x4), picture coordinates if flag 1 (uint16 x2), colours if flag 2 (uint8 x4), triangle indexes (uint16). x goes right, y goes down from 0 to 1000, z comes toward the viewer.
- `models/NAME.webp`: cloth in the top half, cut-out mask in the bottom half.
- Layers: each piece further out is pushed out slightly and wins ties against the one below.

Clothes are tailored shells around the body, with the photo used as cloth. The generator lives in `tools/avatar/` (Python; needs numpy, scipy, opencv-contrib, scikit-image, fast-simplification, playwright).
