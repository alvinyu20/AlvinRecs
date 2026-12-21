# Card tagline and signature dishes for each travel pick (shown in the popup).
EXTRA = {
 "Lahore": ("Punjabi food capital · Mughal monuments", "Nihari, paye, haleem, chargha, and anything on Gawalmandi Food Street"),
 "Isfahan": ("Persian architecture · tilework and bazaars", "Biryani Isfahani (beryani), khoresh mast, gaz nougat, saffron ice cream"),
 "Tbilisi": ("Caucasus crossroads · wine country", "Khachapuri, khinkali, badrijani, churchkhela, qvevri wine"),
 "Tainan": ("Taiwan's old capital · street food", "Beef soup, milkfish congee, coffin bread, danzai noodles, shrimp rolls"),
 "Beijing": ("Imperial capital · hutongs", "Peking duck, zhajiangmian, jianbing, lamb hotpot, Muslim-quarter skewers"),
 "Cusco & Sacred Valley": ("Inca heartland · Andes", "Cuy, alpaca, rocoto relleno, chicharrón, quinoa soup, chicha"),
 "Dali & Yunnan": ("Old towns · Himalayan foothills", "Crossing-the-bridge noodles, wild mushrooms, rushan cheese, Yunnan ham"),
 "Penang (George Town)": ("Hawker capital · Peranakan heritage", "Char kway teow, assam laksa, nasi kandar, cendol, Hokkien mee"),
 "Xi'an": ("Ancient capital · Muslim Quarter food", "Biangbiang noodles, roujiamo, yangrou paomo, liangpi"),
 "Hue & Hoi An": ("Imperial capital · lantern old town", "Bún bò Huế, bánh khoái, cao lầu, Hoi An bánh mì, white rose dumplings"),
 "Addis Ababa & Lalibela": ("Rock-hewn churches · injera culture", "Injera with doro wat, kitfo, shiro, tibs, coffee ceremony"),
 "Kanazawa": ("Edo-era districts · Kenroku-en", "Kaisendon at Omicho market, nodoguro, jibuni, gold-leaf sweets"),
 "Kandy & Colombo": ("Temple of the Tooth · hill country", "Rice and curry, hoppers, kottu roti, lamprais, string hoppers"),
 "Beirut": ("Levantine food · layered history", "Mezze, manakish, kibbeh, shawarma, knafeh"),
 "Chaozhou & Shantou": ("Teochew heartland · beef hotpot", "Beef hotpot, oyster omelette, braised goose, kway teow, gongfu tea"),
 "Yogyakarta": ("Javanese culture · Borobudur & Prambanan", "Gudeg, bakpia, sate klathak, angkringan street stalls"),
 "Puebla": ("Mole birthplace · talavera colonial city", "Mole poblano, chiles en nogada (Aug–Sep), cemitas, chalupas"),
 "Samarkand & Bukhara": ("Silk Road · Registan tilework", "Plov, samsa, lagman, shashlik, Samarkand bread"),
 "Granada & Seville": ("Alhambra · Andalusian tapas", "Free tapas in Granada, salmorejo, jamón ibérico, pescaíto frito"),
 "Kuching": ("Borneo gateway · laksa city", "Sarawak laksa, kolo mee, midin ferns, layer cake"),
 "Kashgar": ("Uyghur old city · Silk Road market", "Polu, lagman, kebabs, naan from tandoor ovens, samsa"),
 "Lima": ("South America's food capital · ceviche & Nikkei", "Ceviche, lomo saltado, anticuchos, causa, Nikkei tasting menus"),
 "Mokpo & Jeolla": ("Korea's food province · southwest coast", "Jeolla banchan spreads, nakji (octopus), hongeo, Mokpo seafood"),
 "Inle Lake": ("Stilt villages · floating gardens", "Shan noodles, tofu nway, fish from the lake, tea leaf salad"),
 "Guangzhou & Shunde": ("Cantonese cooking · UNESCO food city", "Dim sum, roast goose, double-skin milk, Shunde fish dishes, congee"),
 "Siem Reap (Angkor)": ("Angkor temples · Khmer cooking", "Fish amok, lok lak, num banh chok, Kampot pepper crab"),
 "Mérida & Yucatán": ("Maya ruins · cenotes", "Cochinita pibil, panuchos, salbutes, sopa de lima, marquesitas"),
 "Gyeongju": ("Silla capital · royal tombs", "Ssambap, Gyeongju bread, hanjeongsik, bori bap"),
 "Gaziantep": ("UNESCO gastronomy city · baklava & kebab", "Baklava, beyran soup, lahmacun, ali nazik, pistachio everything"),
 "Macau": ("Portuguese-Cantonese fusion · old town", "Pork chop bun, egg tarts, African chicken, minchi, serradura"),
}
import more_travel
EXTRA.update(more_travel.EXTRA)
import wide_travel
EXTRA.update(wide_travel.EXTRA)
