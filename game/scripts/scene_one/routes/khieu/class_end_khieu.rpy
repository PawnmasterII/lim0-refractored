# scripts/scene_one/routes/khieu/class_end_khieu.rpy
# Class-entry story, PL/DN bickering, scene end
# File 3 of 3: Continues from pl_dn_intro_khieu.rpy

# ---------------------------------------------------------------------------
# After the name-preference / teasing resolution
# ---------------------------------------------------------------------------

label khieu_after_tease:
    show pl eating at char_left
    show dn eat at char_right
    show pl eating
    pl "Đúng là [player_name] là người tốt, chứ đâu như ai kia..."
    pl "Nói mãi mà cứ gọi mình là Phong thôi"

    show pl eating
    show dn eat
    dn "Tại tao gọi quen rồi mà"

    show dn eat
    show pl eating
    pl "Thôi mày như lỗ tai trâu ấy nói kiểu gì cũng không thông"

    show pl eating at char_left, angry_shake    # reaction-pass: "đấu đá"
    show dn eat at char_right, angry_shake    # reaction-pass: "đấu đá"
    "Bạn cười trước màn đấu đá của hai người"

    show pl eating
    pl "Mà [player_name] vào học trễ nhỉ, tuần thứ 3 mới bắt đầu"

    show pl eating
    "Bạn nói rằng do ban đầu không canh được, may là có một người nghỉ giữa chừng nên bạn mới xin vào được"

    show dn eat
    dn "Công nhận lớp cô khó xin chỗ ghê luôn á, mãi mình mới lấy được"

    show dn eat
    show pl eating
    pl "Thực ra do nó chơi đểu có người giúp mới vào được đó [player_name], chứ lúc mình đăng kí là lớp kín rồi"

    hide pl
    hide dn

    "Bạn tò mò làm sao để được giúp vào lớp"

    menu:
        "Nói rằng Nghĩa may mắn do có người giúp đỡ":
            jump khieu_nghia_lucky

        "Nói rằng ước gì bạn cũng được đi cửa sau giống vậy":
            jump khieu_back_door


# ---------------------------------------------------------------------------
# How Nghĩa got into the class
# ---------------------------------------------------------------------------

label khieu_nghia_lucky:
    show dn eat at char_right
    show pl eating at char_left
    show dn eat
    dn "À không cũng không khó lắm đâu"
    dn "Tui nhờ bạn xem có ai bỏ lớp không thì đăng kí thui"
    dn "Chứ cũng không có cách nào chắc chắn vô được lớp đâu"

    show dn eat
    show pl eating
    pl "Tóm lại là canh slot nhưng mà nâng cao hơn thôi"

    hide pl
    hide dn

    jump khieu_friendship_comment


label khieu_back_door:
    $ fp_dn -= 1

    show dn eat at char_right
    show dn eat
    dn "Không phải cửa sau đâu"
    dn "Tụi tui giỡn vậy chứ tui vẫn đường đường chính chính đăng kí lớp á"

    hide dn

    jump khieu_friendship_comment


# ---------------------------------------------------------------------------
# PL/DN bickering about their friendship
# ---------------------------------------------------------------------------

label khieu_friendship_comment:
    show dn eat at char_right
    show pl eating at char_left
    show dn eat
    dn "Tại tui nghe danh tiếng cô Duyên lâu rồi."
    dn "Mọi người đều bảo cô dạy hay lắm nên tui muốn học"
    dn "Với lại cũng có bạn học chung nữa nên vui hơn"

    show dn eat
    "(Nghĩa nói rồi chỉ Phong Lê với Gia Khiếu)"

    "Bạn nói rằng có bạn học chung cũng vui hơn thiệt"

    show dn laugh at char_right, laugh    # reaction-pass: "(cười)"
    dn "(cười) Ừa, cảm giác đỡ bỡ ngỡ hơn"

    show dn eat
    show pl eating
    pl "Mà thôi thà tự canh chay còn hơn mắc nợ người khác"
    pl "Hình như Nghĩa phải mua chuộc thằng bạn bọn mình bằng bánh mì đó"

    show pl eating
    show dn eat at char_right, look_away    # reaction-pass: "(né tránh ánh nhìn)"
    dn "(né tránh ánh nhìn) Haha có đâu ba"

    show dn eat
    show pl eating
    pl "Lại còn chối, nhìn mặt mày là biết rồi"

    show pl eating
    show dn eat
    dn "Không hề luôn"

    hide dn
    hide pl

    menu:
        "Nói rằng hai người có vẻ thân thiết":
            jump khieu_they_close

        "Nói rằng hai người có vẻ ghét nhau":
            jump khieu_they_hate


label khieu_they_close:
    show pl eating at char_left
    show dn eat at char_right
    show pl eating
    show dn eat
    pl "Thân bại danh liệt thì có"
    dn "Thân bại danh liệt thì có"

    $ fp_pl += 1
    $ fp_dn += 1

    hide pl
    show dn eat
    show pl eating
    pl "Mình không thể đợi đến lúc hết giờ để không phải ngồi cạnh nó nữa"

    show pl eating
    show dn eat
    dn "Làm như tao thèm ngồi với mày chắc"

    hide dn
    hide pl

    jump khieu_scene_end


label khieu_they_hate:
    show pl eating at char_left
    show dn eat at char_right
    show pl eating
    pl "Đúng rồi đấy, ngày nào nó còn ở đây ngày đấy mình không yên thân nổi"

    show pl eating
    show dn eat
    dn "Câu đấy tao nói mới đúng"

    hide dn
    hide pl

    jump khieu_scene_end


# ---------------------------------------------------------------------------
# Scene end — class wraps up, PL asks for FB adds
# ---------------------------------------------------------------------------

label khieu_scene_end:
    "(Hai người lại tiếp tục chí chóe cãi nhau, bạn thấy hai người như hai anh em đang đánh nhau vậy. Sau đó khi cô Duyên quay xuống thì hai đứa lại chuyển sang im bặt làm bài, thay đổi nhanh đến mức bạn chớp mắt là không kịp để ý luôn.)"

    return

