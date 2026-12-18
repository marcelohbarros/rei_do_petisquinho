Intro Slides Folder (Per World)
===============================

Each world has its own numbered subfolder for levels and intro slides:

  levels/1/          -> World 1 levels (1.txt, 2.txt, ...)
  assets/slides/1/   -> World 1 intro slides (01.jpeg, 02.jpeg, ...)

  levels/2/          -> World 2 levels
  assets/slides/2/   -> World 2 intro slides

Supported slide formats: .png, .jpg, .jpeg, .webp (sorted naturally by name).
If a world's slides folder is empty, the game skips straight into its first level.

Controls while slides are playing:
  - Space / Enter / Right / Click / Xbox A : Next slide
  - Left                                   : Previous slide
  - Esc / Xbox B                           : Skip all slides

Timing can be adjusted in config.py:
  - SLIDE_DISPLAY_DURATION (seconds per slide; set to 0 for manual advance only)
  - SLIDE_FADE_DURATION    (fade-in / fade-out duration in seconds)
