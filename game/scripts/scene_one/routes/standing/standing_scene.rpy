# scripts/scene_one/routes/standing/standing_scene.rpy
# Player chooses to stand instead of sitting (design script pp. 12-24).
#
# Flow: route_standing_scene → standing_help_choice
#         ├─ standing_accept_help → menu (p19) → standing_accept_pl_sit → greet/silent GK
#         │                                  → standing_after_gk_intro → menu (p22) → standing_menu_after
#         └─ standing_refuse_help → MISS OUT game over → choice_initial_hub
#       standing_gk_concern (p23) → standing_menu_after → return (scene_end plays the dismissal)

label route_standing_scene:
    
    "..."
    
    show cd neutral at char_teacher

    duyen "Sao chưa ngồi vậy con?"

    hide cd talk
    show cd neutral at char_teacher, pop_expression
    
    "Bạn hỏi có đứng học được không"
    
    hide cd ntalk
    show cd neutral at char_teacher

    duyen "...Con ngồi xuống học cho tập trung."

    hide cd talk
    show cd neutral at char_teacher, pop_expression

    "Bạn nói rằng đứng học thấy tập trung hơn"
    
    hide cd ntalk
    show cd neutral at char_teacher

    duyen "Vậy… con cứ làm sao cho thoải mái nhé"

    hide cd talk
    show cd neutral at char_teacher, pop_expression
    
    "Bạn gật đầu"
    
    hide cd ntalk
    
    "Bạn đứng nép vào cạnh cửa ra vào và nghe cô giảng."
    
    "Một vài tiếng xì xào đằng sau khiến bạn chú ý."
    
    # 2-character scene - PL left, DN right
    show pl confused at char_left
    show dn awkward at char_right

    unknown "Có phải tao dọa sợ bạn mới rồi không, sao thấy người ta không chịu ngồi bàn mình vậy"

    hide pl confused talk
    show pl confused at char_left
    show dn angry at char_right, pop_expression
    
    unknown "Do mày chứ ai, ai kêu trông mày ăn vụng nhồm nhoàm kinh dị quá. Chắc bạn tưởng mày bị vấn đề đầu óc"
    
    hide pl confused ntalk
    hide dn angry talk
    show dn angry at char_right
    show pl smile at char_left, pop_expression

    unknown "Không. Tao nghĩ bạn chê mày thối đấy."

    hide dn angry ntalk
    hide pl smile talk
    show dn angry at char_right, pop_expression
    show pl smile at char_left

    unknown "Tao thối hồi nào??? Tao tắm trước khi đi học mà"

    hide dn angry talk
    hide pl smile ntalk
    show dn angry at char_right
    show pl surprised at char_left

    unknown "Hay bạn nghĩ mày với tao là người xấu vậy"

    hide dn angry ntalk
    hide pl surprised talk
    show dn awkward at char_right
    show pl surprised at char_left

    unknown "Chắc thế…"

    hide dn awkward talk
    hide pl surprised ntalk
    show pl annoyed at char_left
    show dn awkward at char_right

    unknown "Từ từ, hay do thằng Gia Khiếu vậy, nãy tao thấy bạn đi vào sau nó"

    hide pl annoyed talk
    hide dn awkward ntalk
    show dn annoyed2 at char_right
    show pl ponder at char_left, surprised

    unknown "Ừ chắc do nó rồi, tao mà gặp nó chắc tao cũng xách dép chạy"

    hide dn annoyed2 talk
    hide pl ponder ntalk
    show pl ragebaited at char_left, pop_expression
    show dn annoyed2 at char_right

    unknown "Tại mày đó Khiếu"

    hide pl ragebaited talk
    hide dn annoyed2 ntalk
    
    "Cậu bạn ngồi giữa đánh một phát bộp vào lưng Gia Khiếu"
    
    show gk sleeping drooling at char_center, shiver

    "Cậu ta ngẩng đầu dậy, mặt nhăn lại trông có vẻ khó chịu"

    hide gk sleeping drooling
    show gk wakingup at char_center, pop_expression
    
    if thanked_khieu:
        gk "...Nãy còn giữ cửa cho mà"
    else:
        gk "...Nãy tao còn giữ cửa cho mà.."
        gk "...Còn không cảm ơn…"
        gk "...Mắc gì tại tao…"
    
    gk "Nói chung… không biết"
    
    show gk wakingup yawn at char_center
    
    gk "Để yên tao ngủ.."
    
    show gk wakingup yawn at fade_out
    
    "Bạn muốn thanh minh nhưng lại thấy ngại, nên đành thôi"
    
    hide gk
    "Bạn chăm chỉ học, cho đến khi bê tắc ở một câu hỏi khó"
    scene bg class with scene_fade
    
    "Bài toán này làm bạn cảm thấy mình là một người ngờ nghệch."
    
    "Dường như nhìn thấy bạn loay hoay với bài, cậu bạn \"Không Thối\" liền quay sang."
    
    show dn neutral at char_right

    unknown "[player_gender] không làm được bài này à?"
    
    hide dn neutral talk
    
    menu:
        "Ừ":
            $ trait_nc += 1

        "Ừm, mình chưa gặp dạng này bao giờ":
            $ trait_ss += 1

            show dn smile at char_center, fade_in

        "Ừa, dạng này lạ quá, mình chưa bao giờ làm, mình nghĩ nãy giờ không ra":
            $ trait_cm += 1
    
    hide dn neutral ntalk
    show dn smile at char_center, fade_in
    
    unknown "Nếu [player_gender] muốn tui có thể chỉ cách làm cho"
    
    show dn neutral at char_right
    
    "Bạn nghĩ đây là một lựa chọn quan trọng"

    hide dn neutral ntalk
    
    jump standing_help_choice

label standing_help_choice:
    menu:
        "Đồng ý và cảm ơn":
            jump standing_accept_help
            
        "Từ chối và nhấn mạnh bạn có thể tự làm được":
            jump standing_refuse_help

label standing_accept_help:

    show dn neutral at char_right
    
    unknown "Câu này thì phải đổi sang chế đọ radian trên máy tính trước"
    
    "Bạn gật gù nghe cậu bạn giải từng phần một, khá là dễ hiểu."
    
    unknown "...Rồi giờ ra đáp án rồi nè."
    
    hide dn neutral talk
    show dn neutral at char_center
    
    "Bạn cảm ơn cậu ấy"
    
    $ fp_dn += 3
    
    show dn smile at nod_bounce
    
    unknown "Không có gì đâu ha, lần sau có gì cứ hỏi tui"
    
    hide dn smile talk
    show dn sorry at char_center, pop_expression
    
    unknown "Quên mất, tên tui là Đại Nghĩa. Tên [player_gender] là gì nhỉ"
    
    show dn neutral at char_center
    
    "Bạn giới thiệu tên mình là [player_name]"
    
    show dn neutral

    dn "Mà sao [player_gender] lại đứng học vậy, do bọn tui nhìn dị quá à?"
    
    hide dn neutral talk
    show dn neutral at char_center
    
    "Bạn nói đại một lý do nào đó, chính bạn cũng không biết tại sao mình lại đứng nữa"
    
    hide dn neutral ntalk
    show dn smile at char_center, nod_slow
    
    dn "Thôi lần sau học [player_gender] cứ ngồi xuống đi, tại đứng thấy cũng mỏi chân…"
    
    hide dn smile talk
    show dn awkward at char_center
    
    dn "Cả bọn tui tò mò không tập trung được."
    
    show dn awkward

    "Đại Nghĩa vừa dứt lời, cậu bạn bên cạnh đã ló mặt ra"
    
    hide dn awkward talk
    # Single character - PL centered
    show pl enthusiast at char_left
    
    unknown "Hellu bạn [player_name] nha! Mình là Phong Lê, và mình cũng có cùng thắc mắc với thằng này á!"
    
    hide pl enthusiast talk
    show pl enthusiast at char_center
    
    "Bạn hỏi tại sao hai người lại tò mò về việc bạn đứng, nhưng bạn cũng lờ mờ đoán được lý do"
    
    show pl confused at char_center
    
    pl "Tại mình chưa thấy ai học đứng bao giờ á"
    
    show pl smile at char_center

    pl "Cả làm bài xong cứ thấy cậu đứng cặm cụi nhìn hài hài nên mình bị mất tập trung hì hì"
    
    # 2-character scene - PL left, DN right
    show pl smile at char_left
    show dn smile at char_right
    
    dn "Tui nghĩ là không chỉ có bọn tui mất tập trung đâu.."
    
    hide pl smile ntalk
    hide dn smile talk
    show cd neutral at char_teacher
    
    "Bạn thấy cô Duyên lâu lâu cũng nhìn sang bạn một cách hơi lo ngại, chắc lần đầu cô thấy ai đó đứng học."
    
    show cd neutral at fade_out
    # 2-character scene
    show pl smile at char_left, fade_in
    show dn neutral at char_right
    
    "Bạn cười trừ và nói bữa học sau bạn sẽ ngồi"
    
    hide cd
    show pl smile at char_left
    
    pl "Ngồi với mình nè, nãy mình thấy cậu hỏi bài Nghĩa."
    
    hide pl smile talk
    show pl enthusiast at char_left
    
    pl "Mình cũng giỏi toán lắm á hehe, hỏi mình cũng được này"
    
    hide pl enthusiast talk
    show pl smile at char_left
    show dn smile at char_right
    
    dn "Đúng rồi, câu nào khó thì hỏi Phong ok hơn"
    
    hide dn smile talk
    hide pl smile ntalk

    menu:
        "Nói lần sau sẽ ngồi với Phong":
            $ fp_pl += 2
            jump standing_accept_pl_sit
        
        "Tỏ ra lo ngại về cậu bạn Gia Khiếu sẽ ngồi cạnh bạn nếu bạn ngồi với Phong":
            jump standing_gk_concern
            
label standing_accept_pl_sit:
    pl "[player_name] nói rồi đó nha, lần sau mình sẽ giữ chỗ cho cậu"

    show pl ponder at char_center, fade_in

    pl "Cả để nói Gia Khiếu bớt chắn đường vào nữa"

    show pl annoyed

    pl "Khiếu!"
    pl "Bữa sau bạn mới ngồi với mình, mày phải đàng hoàng lên đấy"
    
    show pl neutral at exit_to_right
    hide dn smile ntalk
    show gk wakingup at char_center
    
    "Gia Khiếu dần ngồi dậy, trên mặt vẫn còn bịt mắt."
    
    hide gk wakingup ntalk
    hide pl

    menu:
        "Chào Khiếu":
            jump standing_greet_gk
            
        "Không nói gì":
            jump standing_silent_gk
    jump standing_menu_after

label standing_greet_gk:
    "Bạn chào Gia Khiếu và giới thiệu bản thân"
    
    show gk wakingup at char_center
    
    gk "...Gia Khiếu"
    
    show gk wakingup at fade_out

    "Gia Khiếu gật đầu một cái, xong lại nằm xuống ngủ tiếp"
    
    $ fp_gk += 1
    
    jump standing_after_gk_intro

label standing_silent_gk:

    show gk wakingup at char_center, fade_in

    "Bạn không nói gì và nhìn chằm chằm vào Gia Khiếu"
    
    hide gk wakingup ntalk
    show gk wakingup at char_center
    
    gk "..."
    
    show gk wakingup at sad_droop, fade_out

    "Gia Khiếu không nói gì, quay đầu sang bên còn lại và ngủ tiếp"
    
    $ fp_gk -= 1
    
    hide gk wakingup ntalk
    show pl confused at char_left
    
    "Phong Lê nhìn thấy sự gượng gạo giữa bạn và Gia Khiếu"
    
    pl "[player_name] có vẻ ít nói phết nhỉ…"
    
    $ fp_pl -= 2
    
    jump standing_after_gk_intro

label standing_after_gk_intro:
    hide gk wakingup ntalk
    hide gk wakingup talk
    # 2-character scene - PL left, DN right
    show pl neutral at char_left
    
    pl "Thằng bạn mình hay ngủ lắm, trong lớp không làm phiền đến [player_name] đâu"
    
    show pl neutral at char_left
    show dn neutral at char_right
    
    dn "Ừm, Gia Khiếu lành tính lắm"
    
    show dn neutral at char_right
    
    "Bạn gật đầu"
    
    hide dn neutral ntalk
    show dn neutral at char_right, pop_expression
    
    dn "Tui làm bài tiếp đây, có gì khó [player_gender] cứ nói tui nhé."
    dn "Tui không giải được thì tui đưa Phong giải"
    
    hide dn neutral talk
    hide pl neutral ntalk
    show pl smile at char_left, pop_expression
    show dn neutral at char_right
    
    pl "Ừm ừm đúng rồi"
    
    hide pl smile talk
    hide dn neutral ntalk
    
    menu:
        "Nói rằng bạn cũng nên tự làm và sẽ chỉ hỏi những câu quan trọng":
            jump standing_self_rely

        "Đồng ý và cảm ơn hai người đã giúp đỡ":
            jump standing_thank_both

label standing_self_rely:
    "Bạn nói mình cũng nên tự làm và sẽ chỉ hỏi những câu quan trọng"

    show dn neutral at char_right, fade_in

    dn "Oke tự làm cũng giúp dễ hiểu bài hơn á"

    show dn neutral at fade_out

    jump standing_menu_after

label standing_thank_both:
    "Bạn cảm ơn hai người đã giúp đỡ"

    show pl laugh at char_left

    pl "Cứ tin mình! Mình giải toán nhanh hơn Max Verstappen đua nữa"

    show pl laugh at fade_out

    $ fp_pl += 1

    hide dn
    hide pl

    jump standing_menu_after

label standing_gk_concern:
    "Tỏ ra lo ngại về cậu bạn Gia Khiếu sẽ ngồi cạnh mình nếu mình ngồi với Phong"

    show pl neutral at char_left

    pl "Khiếu á?"

    hide pl neutral talk

    "Bạn gật đầu, bạn không thích kiểu người vào lớp ngủ gật như vậy"

    "Bạn nghĩ việc ngủ như vậy là không hợp cho môi trường học tập và không nghiêm túc học hành"

    $ fp_gk -= 1

    show pl neutral at char_left
    show dn neutral at char_right

    pl "...À do cậu ấy mệt thôi chứ cậu ấy làm xong bài rồi á"

    hide pl neutral talk
    show pl neutral at char_left

    dn "Ừ nhìn vậy chứ cậu ấy cũng giỏi lắm đấy"
    dn "Cả cậu ấy cũng không kiểm soát được việc ngủ lắm…"

    hide dn neutral talk
    hide pl neutral ntalk
    show pl neutral at char_left
    show dn neutral at char_right

    pl "Lúc nói chuyện rồi [player_name] sẽ thấy Gia Khiếu không phải người như thế đâu"

    hide pl neutral talk
    hide dn neutral ntalk
    show dn neutral at char_right
    show pl neutral at char_left

    dn "Nếu không thích [player_gender] có thể ngồi cạnh tui hoặc giữa tui với Phong cũng được."

    hide dn neutral talk
    hide pl neutral ntalk
    show pl smile at char_left, pop_expression
    show dn neutral at char_right

    pl "Yeah"

    show dn neutral at char_right

    dn "Thôi tui phải làm bài tiếp đây"

    show pl neutral
    show dn neutral

    jump standing_menu_after

label standing_menu_after:

    "Bạn tập trung học bài, thời gian trôi nhanh bất ngờ khi bạn đã quen với lớp và nhịp giảng của cô."

    hide dn
    hide pl

    "Tuy vậy chân bạn khá mỏi khi phải đứng 3 tiếng liền, cả tay bạn cũng phải cầm giấy viết nữa. Bạn quyết định hôm sau sẽ ngồi chứ không đứng nữa."

    return

label standing_refuse_help:
    # DOCX: refusing DN's help -> immediate MISS OUT Game Over.
    # Speaker attribution in DOCX is DN-like (apologetic), not MC.

    show dn sorry at char_right
    dn "À vậy thôi… xin lỗi vì đã làm phiền ông/bà."
    hide dn sorry talk

    "Mặc dù bạn nói vậy nhưng bạn thật sự không hiểu bài."
    "Bạn đứng thù lù như vậy đến hết tiết và vật lộn với những bài toán bạn không tài nào hiểu."
    "Khi hết giờ học, bạn vội vã thu dọn đồ đạc và đi ra khỏi lớp."
    "Sau đó bạn quyết định không đi học ở lớp học thêm này nữa."

    scene black with fade

    "Bạn trôi qua đời học sinh tẻ nhạt bình thường."
    "Tốt nghiệp với tấm bằng bình thường."
    "Đi làm một công việc bình thường."
    "Cuộc sống của bạn xoay quanh hai chữ bình thường."

    ## Game-over card: achievement "MISS OUT" — rewind returns to the choice point
    call screen game_over_card(
        "images/GAMEOVER/MISSOUT/text_1_missout.png",
        "images/GAMEOVER/MISSOUT/missout.png",
        None,
        text1_y=140, title_y=547)

    jump choice_initial_hub
