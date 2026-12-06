# scripts/scene_one/routes/khieu/route_init.rpy
# Gia Khiếu route controller — seat 2, triggered from scene_one_init.
#
# Design script pp. 67-88, split across three files:
#   khieu_arrival.rpy      (pp. 67-74)  sit down, wake him, tissue, "thiên tài" menu
#   pl_dn_intro_khieu.rpy  (pp. 74-82)  meet Phong Lê & Đại Nghĩa, teasing, name preference
#   class_end_khieu.rpy    (pp. 83-86)  class-entry talk, bickering → scene_end

label route_khieu_start:
    call route_khieu_arrival
    return
