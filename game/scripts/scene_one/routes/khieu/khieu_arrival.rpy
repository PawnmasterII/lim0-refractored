# scripts/scene_one/routes/khieu/khieu_arrival.rpy
# Seat 2 — "Ngồi cạnh Gia Khiếu" (design script pp. 67-74).
# Player sits next to the sleeping Gia Khiếu, accidentally wakes him,
# apologises, hands him a tissue, learns how he "listens while asleep",
# then hands off to pl_dn_intro_khieu.rpy (pp. 74-82) → class_end_khieu.rpy.
#
# Flow: route_khieu_arrival → khieu_after_apology → khieu_sleep_question_menu
#       → khieu_question_listen | khieu_question_why_sleep → khieu_question_press
#       → khieu_genius_menu → khieu_genius_yes | khieu_genius_no
#       → khieu_after_genius → jump khieu_pl_dn_intro

label route_khieu_arrival:
    scene bg class with fade
    show gk sleeping at char_center

    "(Bạn ngồi xuống bên cạnh cậu bạn kì lạ, Gia Khiếu, người vẫn đang gục đầu vào bàn.)"
    "(Mặc dù bạn rất cẩn thận trong lúc luồn lách vào chỗ ngồi thì cặp của bạn lại đụng vào lưng cậu ta.)"

    show gk wakingup at char_center with dissolve
    "(Người bạn cứng đờ lại, và khi bạn nhìn sang thì thấy Gia Khiếu đang hơi cử động, sau đó cậu ta vén bịt mắt lên.)"

    show gk wakingup at char_center, wake_up    # reaction-pass: "(mắt lờ đờ)"
    gk "(mắt lờ đờ) ..."

    "(Đối diện trước ánh mắt buồn ngủ của Gia Khiếu, bạn sẽ nói...)"

    menu:
        "Xin lỗi vì đụng vào cậu, mình là [player_name], sau này ngồi đây.":
            $ trait_nc += 1
            jump khieu_after_apology

        "Xin lỗi cậu nha, lỡ làm cậu tỉnh giấc rồi, tên mình là [player_name]. Sau này mình sẽ ngồi ở đây.":
            $ trait_ss += 1
            jump khieu_after_apology

        "Ui cho mình xin lỗi nhiều nha, làm cậu tỉnh giấc mất rồi, mong cậu thứ lỗi. Mình là học sinh mới, [player_name], sau này sẽ là bạn cùng bàn của cậu.":
            $ trait_cm += 1
            jump khieu_after_apology


label khieu_after_apology:
    "(Khiếu nhìn bạn một lúc, chớp mắt chậm rãi, rồi...)"

    show gk neu at char_center
    gk "Chào"

    show gk sleeping at char_center
    "(Sau đó cậu ta tự động xích vào trong để chừa chỗ cho bạn ngồi xuống. Bạn cất cặp mình và lấy sách vở ra rồi nhìn qua Gia Khiếu.)"
    "(Bạn thấy trên khóe miệng cậu ta hình như có gì đó. Sau đó chần chừ nói cho cậu ta biết rằng cậu ta đang dính ke trên cằm.)"

    show gk sleepingDrooling at char_center
    show gk sadden at char_center, sad_droop    # reaction-pass: "lau vội bằng tay áo"
    gk "(nhìn xuống, lau vội bằng tay áo) À…ừ. Gia Khiếu. Thích ngủ"

    show gk wakingup at char_center
    "(Thấy cậu ta lau chưa sạch, bạn lấy gói khăn giấy nhỏ trong cặp ra và đưa cho cậu ta. Khi cậu ta nhìn bạn một cách khó hiểu thì bạn nói rằng cậu lau chưa hết.)"

    show gk annoyed at char_center, look_away    # reaction-pass: "(hơi nhướn mày)"
    gk "(hơi nhướn mày) ...Thế à"
    gk "Cảm ơn"

    # [+1 fp GK]
    $ fp_gk += 1
    $ gave_tissue = True

    show gk neu at char_center
    "(Cậu ta nhận lấy gói khăn giấy, chậm rãi lấy khăn ra và chùi hết vết bẩn.)"
    "(Trong đầu bạn nảy ra một hình ảnh bạn đã từng thấy trong phim, là con lười trong Zootopia. Bạn cố nhịn cười khi hai hình ảnh như chồng khít lên nhau.)"
    "(Gia Khiếu dường như thấy bạn đang cười, cậu ta không nói gì nhưng ánh mắt như đang dò xét bạn để xem bạn thấy cái gì về cậu ta hài để mà cười.)"
    "(Bạn xua tay nói rằng không có gì đâu, cậu ta cũng không ép bạn nói ra.)"

    jump khieu_sleep_question_menu


label khieu_sleep_question_menu:
    show gk sleeping at char_center
    "(Ngồi trong bầu không khí hơi im lặng, bạn thấy vậy nên bắt chuyện với cậu bạn ngáy ngủ cho đỡ ngại.)"
    "(Bạn nói rằng lúc nãy trước khi vào lớp, bạn thấy cậu ta đi ra từ quán xiên bẩn với hai hộp xốp to đùng. Nhưng khi vào lớp bạn không thấy cậu ta cầm nữa, bạn hỏi cậu ta mua trước để chút học xong ăn sao.)"

    show gk neu at char_center
    "(Gia Khiếu hơi lề mề ngồi thẳng dậy một chút rồi nói)"
    gk "Bên kia"

    show gk neu at char_center
    show pl eating at char_left
    show dn eat at char_right
    "(Bạn nhìn theo hướng ngón tay Gia Khiếu chỉ và thấy… hai cậu bạn đang hủy diệt một hộp đồ viên chiên. Không những ăn rất nhanh mà còn multitask khi không ngừng ngoáy bút làm bài.)"
    hide pl
    hide dn

    show gk neu at char_center
    "(Bạn hỏi Gia Khiếu rằng đó là bạn của Gia Khiếu à.)"
    show gk avoidant at char_center  # reaction-pass: "ừm"
    gk "Ừm"

    show gk neu at char_center
    "(Bạn thề rằng bạn thấy Gia Khiếu thì thầm điều gì đó về \"hai thằng phàm ăn\" nhưng bạn không nghe rõ được.)"
    "(Nhưng có gì đó làm bạn tò mò hơn: sao Gia Khiếu không ngồi gần với hai người kia để ăn chung?)"

    show gk sleeping at char_center
    gk "Không đói"
    show gk wakingupYawn at char_center, wake_up    # reaction-pass: "buồn ngủ"
    gk "Buồn ngủ, ở đây rộng dễ ngủ"

    show gk sleeping at char_center
    "(Bạn gật gù công nhận rằng ngồi một mình một bàn có nhiều chỗ để ngủ hơn thật.)"
    "(Bạn cũng quay sang hỏi Gia Khiếu về điều bạn thắc mắc nãy giờ.)"

    menu:
        "Hỏi rằng ngủ vậy nghe giảng kiểu gì.":
            jump khieu_question_listen

        "Hỏi tại sao mới vào lớp mà đã ngủ rồi, cậu đi học để ngủ sao?":
            jump khieu_question_why_sleep


label khieu_question_listen:
    show gk wakingup at char_center
    gk "Vừa ngủ vừa nghe, giải bài trong mơ"
    jump khieu_question_press


label khieu_question_why_sleep:
    # The design script leaves this reply open — keep Gia Khiếu terse, in character.
    show gk sleeping at char_center
    gk "...Ừ. Đi học để ngủ."

    show gk sleeping at char_center
    "(Bạn chờ thêm một câu giải thích, nhưng không có.)"
    jump khieu_question_press


label khieu_question_press:
    show gk sleeping at char_center
    "(Bạn không tin vào tai mình, gặng hỏi lại là Gia Khiếu có đang đùa không.)"

    show gk sleeping at char_center
    gk "..."

    "(...)"

    show gk sleeping at char_center
    gk "…"

    "(Bạn hỏi lại lần nữa là có phải cậu ấy nói thật không.)"
    "(Đáp lại bạn là cái gật đầu hững hờ của Gia Khiếu.)"

    jump khieu_genius_menu


label khieu_genius_menu:
    show gk sleeping at char_center

    menu:
        "Hỏi Gia Khiếu thiên tài à?":
            jump khieu_genius_yes

        "Phủ nhận Gia Khiếu và khẳng định cậu ta đang trêu bạn.":
            jump khieu_genius_no


label khieu_genius_yes:
    show gk laugh at char_center, laugh    # reaction-pass: "nhoẻn miệng cười"
    "(Bạn thấy Gia Khiếu hơi nhoẻn miệng cười, hình như câu bạn vừa nói đã chọc cười cậu ta.)"

    # [+1 fp GK]
    $ fp_gk += 1

    show gk avoidant at char_center  # reaction-pass: "ừm,"
    gk "Ừm, như âm thanh trắng nghe khi đi ngủ, vừa nghe vừa ngủ là học được"
    gk "Cả đọc bài trước khi đi học"

    show gk neu at char_center
    "(Bạn nói rằng hóa ra Gia Khiếu là một người chăm học kiểu mẫu.)"

    show gk neu at char_center
    gk "Không phải"
    gk "Giải bài tốt, điểm tốt, được ăn nhiều bánh mì và sữa đậu nành"

    show gk neu at char_center
    "(Bạn hết nói nổi, không ngờ trong học tập cũng có chỗ cho lạm phát vật chất.)"

    show gk neu at char_center, nod    # reaction-pass: "(gật đầu)"
    gk "(gật đầu) Có mục tiêu, mới muốn làm"

    show gk neu at char_center
    "(Bạn cười vì lý do cố gắng khá là ngây ngô của Gia Khiếu. Trong khi cậu ấy nói rằng hai người bạn của mình phàm ăn, thì lại học vì đồ ăn.)"
    "(Cười xong, bạn nói rằng chắc Gia Khiếu học giỏi lắm, mục tiêu nghe có vẻ ngon vậy mà.)"

    jump khieu_after_genius


label khieu_genius_no:
    # [-1 fp GK]
    $ fp_gk -= 1

    show gk annoyed at char_center
    gk ".. không tin thì thôi"

    show gk sleeping at char_center
    "(Bạn nghĩ rằng Gia Khiếu đang nói xạo và chỉ là một người cố gắng rất nhiều nhưng tỏ ra không quan tâm. Dẫu vậy, bạn vẫn nói chắc cậu ấy học giỏi lắm.)"

    jump khieu_after_genius


label khieu_after_genius:
    show gk wakingup at char_center
    gk "Học được"

    show gk neu at char_center
    "(Sau đó Gia Khiếu giơ lên một tờ đề cương chi chít dấu tích đỏ, trên cùng là 2 số 10 to đùng. Làm sao cậu ta lại có được 2 con 10 trên một bài kiểm tra vậy, hình như hơi ảo quá thì phải.)"
    "(Bạn lắc đầu bỏ qua suy nghĩ đó, liền nhờ Gia Khiếu sau này có gì giúp đỡ bạn nhiều vì bạn hơi yếu môn toán.)"

    show gk smile at char_center, bounce    # reaction-pass: "(giơ tay ok lên)"
    gk "(giơ tay ok lên)"

    hide gk
    jump khieu_pl_dn_intro
