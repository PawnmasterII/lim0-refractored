# scripts/scene_one/shared/sleeping_scene_2.rpy
# GK sleeping scene variant 2 — MC sits between GK & PL (seat1, PL route)

label gia_khieu_sleeping_scene_2:

    show screen snoring_overflow
    "KHỌTTTTTTTTTTTTTTTTTTTTTTTTTT"
    hide screen snoring_overflow

    show gk sleepingDrooling at char_center, fade_in, dozing

    "Gia Khiếu bất ngờ phát ra tiếng ngáy \"khọt\" rõ to. Bạn và hai người kia cùng quay sang."

    hide gk

    "Bạn giật mình thấy quyển tập của mình hơi ướt ướt."

    show pl fakecry at char_left

    show pl surprised at char_left, surprised    # reaction-pass: "trời ơi"
    pl "Trời ơi, nó ngủ chảy ke lên tập tao bạn mới kìa."

    show pl annoyed

    pl "Ê dậy coi mày gây chuyện rồi kìa"

    show pl fakecry

    pl "Thay mặt nó xin lỗi [player_name] nhiều nha, để tí mình bắt nó đền tập mới cho [player_name]"


    show dn neutral at char_right
    hide pl

    dn "Đó là Gia Khiếu, học Phổ Thông Năng Khiếu ngay gần lớp này á."

    show dn neutral

    "Bạn bất ngờ khi thấy cậu ta ngủ gật trong lớp"

    show dn neutral

    show dn sweatytired    # context-pass: "mệt quá"
    dn "Chắc dạo này mệt quá, thấy ngủ nhiều hơn bình thường"
    dn "Có gì cậu bỏ qua nhé, nó không cố ý đâu"

    show dn awkward
    show gk sleepingDrooling at char_right, fade_in, dozing

    "Nhìn thấy bạn có vẻ nhìn Gia Khiếu với ánh mắt hơi nghi ngờ, Nghĩa bèn nói tiếp"

    show gk sleepingDrooling
    show dn neutral

    dn "Nhìn vậy chứ giỏi lắm đó nha"
    dn "Chắc nó thua cái máy tính Casio mỗi cái tem chống hàng giả thôi."

    show gk sleepingDrooling at char_right

    dn "À thua pin nữa, thằng này giải toán 5p là phải sạc pin 3 tiếng lận."

    hide dn

    "Phong vẫn đang cố đánh thức Gia Khiếu dậy"

    show pl ragebaited at char_left

    pl "Ê Khiếu, dậy coi!"

    show pl neutral
    show gk sleeping at char_center

    gk "Hả..."

    show gk sleeping

    pl "Chảy dãi lên tập người ta rồi."

    show gk wakingup

    pl "Dậy mà xin lỗi đi!"

    hide gk
    hide pl

    menu menu_sleeping_scene_2:
        "Nói không sao và lấy khăn giấy ra đưa cho Gia Khiếu":
            $ fp_gk += 2

            "Bạn đặt vài tờ khăn giấy trước mặt Gia Khiếu, sau đó bạn lấy giấy để lên chỗ bẩn trên tập. Hơi gớm thật, nhưng may đây là tập cũ."

            show pl neutral at char_left

            pl "Xin lỗi [player_name] nhiều nha, để mình nói nó không lần sau bị vậy tiếp nữa"

            show pl neutral

            show gk wakingup at char_center

            "Gia Khiếu cũng lờ mờ mở mắt nhìn bạn, tay cầm giấy ăn nhưng không dùng để lau mà chỉ để đấy"

            show gk surprised

            "Khi thấy đã lỡ làm ướt tập bạn, cậu ấy có vẻ tỉnh hơn một chút"

            show gk neu

            gk "Xin lỗi… bữa sau mang tập mới bù"
            gk "...Bình thường không ai ngồi đây"
            gk "...Để …quay qua bên kia ngủ"

            show gk sleeping at char_center, dozing    # reaction-pass: "gục xuống"

            "Gia Khiếu lại tiếp tục gục xuống bàn ngủ, lần này là chảy nước dãi lên tập của chính mình"

            show pl annoyed

            pl "Ngủ tiếp hả ba, mày làm xong bài chưa"

            hide gk
            show pl neutral
            show gk wakingup at char_center, wake_up    # reaction-pass: "(vẫn nằm trên bàn"

            gk "(vẫn nằm trên bàn) ...rồi"

            show pl neutral
            show gk sleeping

            pl "Thế đáp án câu 10 là gì"

            show pl neutral
            show gk sleeping

            gk "B"

            show gk sleeping
            show pl neutral

            pl "Câu 3 thì sao"

            show gk sleeping
            show pl neutral

            gk "A"

            show pl neutral
            show gk sleeping

            pl "Còn câu 12"

            show gk sleeping
            show pl neutral

            gk "A"

            show gk sleeping
            show pl surprised

            pl "Đâu, C mà"

            show gk sleeping
            show pl surprised

            gk "Chưa đổi cận lúc nguyên hàm"

            show gk sleeping

            pl "0_0"

            hide pl
            hide gk

            menu menu_reaction_2:
                "Cảm thán Gia Khiếu ngủ nhưng vẫn làm đủ bài":

                    show dn neutral at char_right

                    dn "Ừm thực ra nhiều khi không phải nó ngủ đâu"
                    dn "Kiểu nó đọc đề rồi nằm nghĩ á"
                    dn "Nhìn vào có vẻ hơi ảo ma chứ nó có làm bài như bọn mình hết"

                    show dn neutral

                    "Bạn ồ một cái và gật đầu"

                    "Nghĩa nói xong liền quay qua phía Gia Khiếu"

                    show dn neutral

                    dn "Này dậy đi, tra đáp án với tao nữa"

                    show dn neutral
                    show gk wakingup at char_center, wake_up    # reaction-pass: "(vẫn nằm trên bàn"

                    gk "(vẫn nằm trên bàn) đanggg..ngủ..mà.."


                "Phàn nàn rằng Gia Khiếu nói chuyện có vẻ hơi cộc cằn":
                    $ fp_gk -= 2

                    show pl neutral at char_center

                    pl "Không phải đâu do nó nói chuyện lèm bèm nên nhiều chữ nghe không ra á"
                    pl "Mình chơi với nó phải vài năm mới bắt đầu nghe hết được mấy từ nó nói trong câu"
                    pl "Quen rồi là biết nó nói có chủ ngữ vị ngữ đàng hoàng đó"

                    show pl neutral at fade_out

                    "Bạn ồ một cái và gật đầu"

                    "Bạn thấy Nghĩa đang quay qua phía Gia Khiếu"

                    show dn neutral at char_right

                    dn "Này dậy đi, tra đáp án với tao nữa"

                    show gk wakingup at char_center, wake_up    # reaction-pass: "(vẫn nằm trên bàn"

                    gk "(vẫn nằm trên bàn) đanggg..ngủ..mà.."


        "Hỏi Gia Khiếu tại sau cậu ta đóng tiền đi học để ngủ":
            $ fp_gk -= 2

            show gk annoyed at char_center, look_away    # reaction-pass: "khó chịu"

            "(Gia Khiếu không gỡ bịt mắt ra, nhưng bạn cảm thấy giọng cậu ta hơi khó chịu)"

            show gk sleeping

            gk "… Vẫn nghe giảng mà"
            gk "Nghe xong làm bài tiếp"
            gk "...Mà ai đây?"

            show gk sleeping

            show pl neutral at char_left

            pl "Bạn mới trong lớp đó, nãy mày chào rồi mà"

            show gk sleeping
            show pl neutral

            gk "Mới đổi tên hả, tao hỏi bạn mới"


            show pl surprised

            pl "??? *flashes serious monkey meme"

            show gk sleeping
            show pl surprised

            show gk wakingup at char_center, wake_up    # reaction-pass: "(vẫn nằm trên bàn"
            gk "(vẫn nằm trên bàn, giọng ngái ngủ) Cả làm xong bài rồi"

            show gk sleeping
            hide pl

            "Bạn nhắc đến việc từ lúc vào học đến giờ mới được 15 phút thôi"

            show dn neutral at char_right

            dn "Thì do nó là casio mà, làm nhanh lắm"


            dn "Ê tiện thể mày tra đáp án với tao cái"

            show gk sleeping

            gk "Ờ…"

            show gk sleeping
            show dn neutral

            "Bạn thấy những người học giỏi thật kì lạ…"

    show dn neutral
    show gk sleeping

    "..."

    show gk sleeping
    show dn neutral

    "Bạn tập trung học bài, thời gian trôi nhanh bất ngờ khi bạn đã quen với lớp và nhịp giảng của cô."
    

    return
