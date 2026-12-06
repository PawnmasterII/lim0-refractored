# scripts/scene_one/game_over/game_over_screen.rpy
## ============================================
## GAME OVER CARD (screen)
## Composes the layered art in images/GAMEOVER/ the way the artist's per-layer
## export in images/GAMEOVER/MISS OUT/ places it on a 1920x1080 canvas:
##   red title top-left (87,100) · white paper panel right (997,80)
##   stamp on the paper (1467,564) · rewind button bottom-left (114,769)
## The rewind button (or any click / Enter) returns to the caller.
## ============================================

screen game_over_card(text1, title, text2, text1_y=140, title_y=400, text2_y=650):
    modal True

    ## The card is modal, so the quick-menu bar would be visible but dead:
    ## hide it while the card is up, restore it when the card closes.
    on "show" action SetVariable("quick_menu", False)
    on "hide" action SetVariable("quick_menu", True)
    add "images/GAMEOVER/HEALTH/game_over.png" pos (87, 100)
    add "images/GAMEOVER/HEALTH/paper.png" pos (997, 80)
    add text1 xcenter 1405 ypos text1_y
    add title xcenter 1405 ypos title_y
    if text2 is not None:
        add text2 xcenter 1405 ypos text2_y
    add "images/GAMEOVER/HEALTH/stamp.png" pos (1467, 564)
    add "images/GAMEOVER/HEALTH/you_should_go_back.png" pos (87, 690)
    imagebutton:
        pos (114, 769)
        idle Transform("images/GAMEOVER/HEALTH/rewind.png", alpha=0.85)
        hover Transform("images/GAMEOVER/HEALTH/rewind.png", alpha=1.0)
        focus_mask True
        action Return()
    key "dismiss" action Return()
    key "K_RETURN" action Return()
