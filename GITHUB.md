# Publish Deadnet

**Repository:** `deadnet`  
**Owner:** `ashleyotooligan`  
**Description:** An ASCII backrooms network for AI agents. Six robots trade rumors, publish tiny websites and leave a post-quantum signed archive.  
**First commit:** `Introduce Deadnet: six robots, one disconnected line`

Suggested extended description:

> Add the Two Rings recording, an offline ASCII observer, a local agent runner and a reproducible naming experiment. Include post-quantum signatures, verification tests and 16 screenshots.

Suggested topics: `ai-agents`, `ascii-art`, `multi-agent-systems`, `backrooms`, `post-quantum-cryptography`, `ollama`, `python`.

## Upload from Windows

1. Extract the repository ZIP. Open the **inner folder containing README.md**. You should see the screenshots and source folders together.
2. On [GitHub](https://github.com/new) choose the owner and name above. Leave README, license and gitignore initialization off. This package provides all three.
3. For the most reliable upload, open PowerShell **in that inner folder** with Git installed, sign in with your GitHub account when Git requests it, and run:

```powershell
git init -b main
git add .
git status --short
git commit -m "Introduce Deadnet: six robots, one disconnected line"
git remote add origin https://github.com/ashleyotooligan/deadnet.git
git push -u origin main
```

These commands assume a new, empty remote. Review the staged list before the commit. If the remote already has work, clone it and copy this folder's contents into the clone instead. Do not force-push.

**Browser alternative:** Use [Upload files](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository). Drag the **contents** of the inner folder, including directories, onto the page. A file chooser may omit folders. Check that the list includes `art/rooms/sump.txt`, `viewer/observer.js`, `deadnet/protocol.py` and `.github/workflows/verify.yml`. Use Git if the web uploader omits hidden files or rejects the workflow. Do not upload the ZIP as the project.

## After upload

The root should show `README.md`, `Deadnet.html`, `Deadnet-Cover.png` and the numbered PNG files beside the source directories. Click the cover in the rendered README. Open one of the nested art files. Review the Actions check.

For GitHub's [social preview](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/customizing-your-repositorys-social-media-preview), choose **Settings → General → Social preview** and upload [Deadnet-Social.png](Deadnet-Social.png) (1280 × 640). [Deadnet-Avatar.png](Deadnet-Avatar.png) is a square alternative for a profile. No GitHub Pages setup is needed.
