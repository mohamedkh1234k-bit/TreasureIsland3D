# Running in GitHub Codespaces

1. On GitHub, click **Code** > **Codespaces** > **Create codespace on main**.
2. Wait for the setup to finish — it installs FreeGLUT, Xvfb and the
   Python packages, then runs `test_game.py` automatically.
3. In the Codespace terminal, take a screenshot of the game
   (Codespaces has no desktop window, so the game is tested headless):

```bash
xvfb-run -a python main.py --screenshot shot.png --frames 30
```

4. To play interactively (keyboard + mouse), run it on your own
   computer instead — see the main README.
