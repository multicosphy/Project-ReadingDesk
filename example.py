"""Synthetic examples. No downloads, keys, user files or model calls."""


def populate(root):
    from desk import create, draft_for, draft_path, dump, index, notes, pending, publish, sources

    create(root / "Inbox/papers/财报改期札记.txt",
           "财报改期札记（自写的虚构教学例子）\n"
           "公司原定周五收盘后发财报，周三收盘后公告改到下周五收盘后。\n"
           "两周都没有节假日。两个窗口都在各自那周的周一开盘买入，算到周五收盘。\n"
           "年底下载的财报日历只留了最终日期，按它回算，买入落在下周一开盘。\n"
           "按最初的日历，原定那周的周一开盘就已成交。\n"
           "改期公告只能影响公告之后的委托，不能挪动已成交的买单。\n")
    create(root / "Inbox/books/北屋.txt",
           "《北屋》节选（虚构）\n"
           "第一章　抽屉\n"
           "北屋的抽屉过了梅雨就不好拉。我蹲下来，用膝盖抵着柜脚，一使劲，里面的纽扣都滚到了前头。\n"
           "垫抽屉的旧报纸缺了一角，剪口正落在菜价那一栏。母亲剪纸样从不另找纸，哪张够大就拿哪张。\n"
           "\n"
           "我把纽扣拢到手心，拣出两颗一样的。一颗翻过来，背面还缠着一截褪色的蓝线。我用指甲挑了两下，没挑开。\n"
           "第二章　楼上的水声\n"
           "楼上拧开了水龙头。我等了一会儿，以为又要从窗外喊人，这回没有。\n")
    series = root / "Inbox/articles/修书散记"
    series.mkdir()
    create(series / "01 折角.md",
           "# 折角\n\n"
           "（虚构）书压了一夜，折角摊平了，迎着窗还是能看见那条斜线。翻回去才发现，另一页也折在同一段账目上。\n")
    create(series / "02 夹纸.md",
           "# 夹纸\n\n"
           "（虚构）拆开封底，夹层里有一小截方格纸，铅笔写着「还差半页」。纸条没有粘住，翻个身就掉了出来。\n")
    items = sources(root, None)
    for sid, src in items.items():
        if src["kind"] == "articles":
            continue
        history = notes(root)
        draft = draft_for(src, history)
        if src["kind"] == "papers":
            draft.update(
                title="财报改期不能重排买单",
                question="财报前五天，该按哪张日历算？",
                body="公司原定周五收盘后发财报，周三收盘后才公告改到下周五收盘后。"
                     "两周都没有节假日，两个窗口都从各自那周的周一开盘算到周五收盘。"
                     "年底下载的日历只留了最终日期，照它回算，买在下周一开盘。"
                     "可照最初的日历做，原定那周的周一开盘就已经买了，改期公告那时还没发。\n\n"
                     "按最终日期对齐，可以看财报公布前股价怎么走，不能把那五天的收益当成策略赚到的钱。"
                     "我会先找每次排期和改期的公告时刻，逐日还原下单前能看到的日历。"
                     "周三盘后才收到的消息，最早也只能拿来决定周四怎么交易；周一那笔照样留在账上。",
                evidence=[
                    dict(file=1, location="L2", claim="周三盘后才宣布改期", quote="周三收盘后公告"),
                    dict(file=1, location="L4", claim="事后日历没有保留旧排期", quote="只留了最终日期"),
                    dict(file=1, location="L5", claim="按旧排期，买单在改期前已成交", quote="周一开盘就已成交"),
                ],
            )
        else:
            draft.update(
                title="抽屉底下那张报纸",
                question="翻抽屉时，怎么想起了母亲？",
                body="最先看见的是报纸上少了一块，那一刀还切进了菜价栏。"
                     "写到这儿才提母亲，原来她剪纸样随手就用报纸。"
                     "扣子也是，拣的时候只看正面，翻过来才看见蓝线。"
                     "线褪了色，还缠得紧，用指甲挑两下都没挑开。",
                evidence=[
                    dict(file=1, location="L4", claim="剪口的位置", quote="剪口正落在菜价那一栏"),
                    dict(file=1, location="L6", claim="一颗扣子背面还留着旧线", quote="缠着一截褪色的蓝线"),
                ],
                complete=False, next="第二章《楼上的水声》",
            )
        create(draft_path(root, sid, src, history), dump(draft))
        publish(root, sid, src, history)
    history = notes(root)
    index(root, history, list(pending(items, history)))
