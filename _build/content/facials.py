"""Content for /facials. Imported from Wix; edit freely, then run python3 _build/build.py"""

PAGE = {'hero': {'title': 'Facials in Cincinnati',
          'sub': 'Glass Skin, signature, hydrating and sculpting facials in Over-the-Rhine and on the West Side'},
 'intro': ['Your skin works hard. Let it clock out for an hour. Omega Beauty & Wellness offers luxury facials in '
           'Cincinnati at two spas: Omega OTR on 12th Street in Over-the-Rhine and Omega West on Harrison Avenue. '
           'Every facial is tailored to what your skin needs that day, whether that’s breakouts, dryness, dullness, '
           'redness, fine lines or uneven texture, using advanced techniques and high-performance skincare.'],
 'sections': [{'type': 'menu',
               'title': 'Skin Treatments',
               'intro': ['Not sure where to start? Book a 30-minute skin care consultation. We’ll look at your skin, '
                         'listen to what you love and what you’d like to change, then suggest the treatments and '
                         'products that will help most. The $50 deposit goes toward your first service.'],
               'items': [{'name': 'Glass Skin Facial',
                          'price': '$199',
                          'desc': ['Designed to deeply cleanse, lift, and hydrate the skin through dermaplaning, '
                                   'microcurrent technology, and soothing massage for a flawless, glass‑skin glow.'],
                          'img': 'glass',
                          'book': 'https://booking.omegabeautycincy.com',
                          'dur': '90 min'},
                         {'name': 'Omega Signature Facial',
                          'price': '$165 / $195',
                          'desc': ['Designed as a completely customized facial experience tailored to your skin’s '
                                   'unique needs in the moment. A 60 or 90 minute adaptive ritual where your '
                                   'esthetician curates every step—from exfoliation and targeted treatments to '
                                   'massage and advanced modalities—for a fully personalized, intentional treatment '
                                   'that delivers exactly what your complexion needs that day.'],
                          'book': 'https://booking.omegabeautycincy.com',
                          'dur': '60 min / 90 min',
                          'img': 'signature'},
                         {'name': 'LED Light Therapy',
                          'price': '$40',
                          'desc': ['LED Light Therapy is a painless, non-invasive treatment that helps achieve a '
                                   'wide range of goals to boost skin health and radiance. The treatment is adjusted '
                                   'for each client to deliver what your skin needs such as calming of inflammation, '
                                   'stimulating collagen production, reducing the appearance of fine lines, '
                                   'improving acne or smoothing uneven tone. Treatment itself lasts 20 minutes so it '
                                   'is best enjoyed when paired with another service such as a facial, Japanese Head '
                                   'Spa or Day Package.',
                                   'HOW TO BOOK WITH ANOTHER SERVICE: First Select this service and then choose “Add '
                                   'Another Service” below. Select from any service or package on our menu before '
                                   'moving on to provider selection. Interested in dramatic long-term results? Ask '
                                   'during your visit about incorporating LED light therapy into a treatment plan.'],
                          'img': 'led',
                          'book': 'https://booking.omegabeautycincy.com',
                          'dur': '30 min'},
                         {'name': 'Brightening Facial',
                          'price': '$165',
                          'desc': ['Designed to revitalize dull, dry skin with vitamin‑rich exfoliation and targeted '
                                   'brightening therapy.'],
                          'book': 'https://booking.omegabeautycincy.com',
                          'dur': '75 min',
                          'img': 'brightening'},
                         {'name': 'Intense Hydration Facial',
                          'price': '$165',
                          'desc': ['Designed to flood the skin with deep, lasting moisture to revive dryness and '
                                   'restore soft, supple radiance.'],
                          'img': 'intense-hydration',
                          'book': 'https://booking.omegabeautycincy.com',
                          'dur': '60 min'},
                         {'name': 'Skin Food Facial',
                          'price': '$165',
                          'dur': '60 min',
                          'desc': ['A nutrient‑dense, fully organic facial designed to “feed” the skin with '
                                   'whole‑plant actives, cold‑pressed oils, and bioavailable vitamins. Every step '
                                   'focuses on replenishing, restoring, and strengthening the skin barrier using '
                                   'ingredients that come directly from nature — nothing synthetic, nothing harsh, '
                                   'just pure skin nutrition.'],
                          'book': 'https://booking.omegabeautycincy.com',
                          'img': 'red-jelly-mask-facial'},
                         {'name': 'Spa Facial',
                          'price': '$125',
                          'desc': ['Designed to deeply cleanse, exfoliate, and nourish the skin while providing '
                                   'full‑body relaxation. Includes elevated face, neck and chest massage.'],
                          'book': 'https://booking.omegabeautycincy.com',
                          'dur': '60 min',
                          'img': 'spa-facial'},
                         {'name': 'Dermaplane Facial',
                          'price': '$130',
                          'dur': '60 min',
                          'desc': ['Designed to gently remove dead skin and peach fuzz for a smoother, brighter, '
                                   'instantly refreshed complexion.'],
                          'book': 'https://booking.omegabeautycincy.com',
                          'img': 'facial-skin-treatment-hands'},
                         {'name': 'Bearcat Facial',
                          'price': '$90',
                          'dur': '45 min',
                          'desc': ['In and out between classes: the Bearcat Facial pairs dermaplaning with a fast '
                                   'facial for an instant college-ready glow.'],
                          'book': 'https://booking.omegabeautycincy.com',
                          'img': 'otr-facial-in-progress'},
                         {'name': 'Back Facial',
                          'price': '$125',
                          'desc': ['Designed to deeply cleanse, exfoliate, and clarify the back while targeting '
                                   'congestion, breakouts, and uneven texture.'],
                          'img': 'backfacial',
                          'book': 'https://booking.omegabeautycincy.com',
                          'dur': '60 min'},
                         {'name': 'Acne Facial',
                          'price': '$125',
                          'desc': ['Designed to target breakouts, balance oily skin, and calm inflammation through '
                                   'deep cleansing, gentle exfoliation, and thorough extractions.'],
                          'book': 'https://booking.omegabeautycincy.com',
                          'dur': '60 min',
                          'img': 'acne'},
                         {'name': 'Calm Skin Facial',
                          'price': '$145',
                          'desc': ['Designed for delicate, reactive, and rosacea‑prone skin, calming redness, '
                                   'reducing inflammation, and strengthening the skin’s natural barrier.'],
                          'img': 'calm-skin',
                          'book': 'https://booking.omegabeautycincy.com',
                          'dur': '60 min'},
                         {'name': "Gentleman's Facial",
                          'price': '$125',
                          'desc': ['Designed to address shaving irritation, clogged pores, and rough texture with '
                                   'deep cleansing, exfoliation, and soothing relief.'],
                          'book': 'https://booking.omegabeautycincy.com',
                          'dur': '60 min',
                          'img': 'gentleman'},
                         {'name': 'The Omega Man',
                          'price': '$150',
                          'desc': ['Designed to restore clarity, refine texture, and sharpen your look with a '
                                   'powerful deep‑cleansing facial followed by a precise brow trim and tweeze.'],
                          'img': 'omega-man',
                          'book': 'https://booking.omegabeautycincy.com',
                          'dur': '75 min'}]},
              {'type': 'menu',
               'title': 'Face Sculpting',
               'intro': ['Re-shape and tone the face with non-invasive face sculpting techniques including gua sha '
                         'and microcurrent to give the skin a more lifted appearance.'],
               'items': [{'name': 'Gua Sha Facial',
                          'price': '$125',
                          'desc': ['Designed to reduce puffiness, sculpt facial contours, and boost circulation '
                                   'through the gentle, rhythmic use of jade or rose quartz tools.'],
                          'img': 'guasha',
                          'book': 'https://booking.omegabeautycincy.com',
                          'dur': '60 min'},
                         {'name': 'Advanced Sculpting Facial',
                          'price': '$199',
                          'desc': ['Designed to lift, tone, and rejuvenate the skin through microcurrent muscle '
                                   'sculpting, facial massage and the contour‑defining art of Gua Sha.'],
                          'book': 'https://booking.omegabeautycincy.com',
                          'dur': '75 min',
                          'img': 'adv-sculpt'},
                         {'name': 'Face Yoga',
                          'price': '$150',
                          'desc': ['Designed to activate and strengthen facial and neck muscles through targeted '
                                   'exercises and therapeutic massage techniques, naturally lifting, toning, and '
                                   'rejuvenating the skin.'],
                          'img': 'faceyoga',
                          'book': 'https://booking.omegabeautycincy.com',
                          'dur': '60 min'}]},
              {'type': 'menu',
               'title': 'Chemical Peels',
               'intro': ['The Reparative Chemical Peel begins with a 30-minute consultation. A $50 deposit is '
                         'required and is applied to your peel.'],
               'items': [{'name': 'Red Carpet Chemical Peel',
                          'price': '$100',
                          'dur': '30 min',
                          'desc': ['This event ready peel delivers instant hydration, exfoliation, and brightening '
                                   'with no downtime, improving fine lines, radiance, texture, and discoloration for '
                                   'a smooth, luminous complexion.'],
                          'img': 'red-carpet-chem',
                          'book': 'https://booking.omegabeautycincy.com'},
                         {'name': 'Reparative Chemical Peel',
                          'price': '$250',
                          'dur': '60 min',
                          'desc': ['The Smart TCA Peel by SkinCeuticals is a powerful superficial peel that deeply '
                                   'exfoliates dull, damaged skin to reveal a smoother, brighter, more even‑toned '
                                   'complexion.'],
                          'book': 'https://booking.omegabeautycincy.com',
                          'img': 'reparative-chem-peel'}]},
              {'type': 'text',
               'title': 'What to Expect',
               'intro': ['Once we get you checked in, your esthetician will come meet you in the lobby and bring you '
                         'back to your service area. They will do quick consultation which includes a skin analysis. '
                         'This is to determine what your skin needs and which products are best suited for you (No '
                         'upcharge! Products are included). You are then given a spa gown to change into. When you '
                         'return, we will have you relax on your spa bed to begin service.',
                         'Each of our facials use methods and products that have been designed for the best '
                         'experience and results possible. Your experience starts with a cleanse followed by a cozy '
                         'steamed towel to open the pores and then a thorough regimen, whether it be to repair, '
                         'sculpt or peel.',
                         'In addition to being a relaxing experience, facials are a great opportunity to reset your '
                         'own at-home care regimen from a clean starting point. Your esthetician will offer '
                         'suggestions on how to best care for your skin. This might includes products, methods or '
                         'services.'],
               'items': []},
              {'type': 'text',
               'title': 'Things You Should Know',
               'intro': [],
               'items': [{'term': 'Arrival',
                          'text': 'Please arrive 15 minutes before your scheduled appointment time. This allows you '
                                  'plenty of time to fill out your client intake form and to meet your esti!'},
                         {'term': 'Skin Sensitivity',
                          'text': 'Inform your esthetician about any skin conditions, allergies, or sensitivities '
                                  'you may have. This helps us tailor the facial to your specific needs and avoid '
                                  'any potential irritants.'},
                         {'term': 'Medical History',
                          'text': 'If you have any medical conditions or are on any medications, inform your '
                                  'esthetician before the facial. Certain health issues or medications can affect '
                                  'how your skin reacts to treatments.'},
                         {'term': 'Avoid Sun Exposure',
                          'text': "Don't get me wrong, we all love our sun but it is best to avoid direct exposure "
                                  'before and after a facial, as sunburnt or overly tanned skin can be more '
                                  'sensitive and prone to irritation during your treatment.'},
                         {'term': 'Makeup Removal',
                          'text': 'Arrive at the appointment with a fresh face, free from makeup and other skincare '
                                  "products. This ensures your esthetician can effectively assess your skin's needs "
                                  'and perform the facial properly.'},
                         {'term': 'Hydration',
                          'text': "Stay well-hydrated before and after the facial to optimize your skin's "
                                  'receptiveness to treatments and promote healing and rejuvenation.'},
                         {'term': 'Downtime',
                          'text': 'Some facials may cause temporary redness or mild irritation, so for more invasive '
                                  "treatments it's good to schedule your facial when you can allow your skin to rest "
                                  'afterward if needed.'},
                         {'term': 'Communicate Preferences',
                          'text': "Don't hesitate to communicate your preferences during the facial. If a particular "
                                  'product or technique feels uncomfortable, not enough pressure, whatever it may '
                                  'be, we are here to pamper YOU!'},
                         {'term': 'Relax',
                          'text': 'Finally, relax and enjoy the experience! Facials are meant to be soothing and '
                                  'rejuvenating, so take this time to unwind and indulge in some self-care.'}]},
              {'type': 'text',
               'title': 'Benefits',
               'intro': ['A facial offers a range of benefits, including:'],
               'items': [{'term': 'Skin Health',
                          'text': 'Through deep cleansing, exfoliation, and targeted treatment masks, a facial '
                                  'supports overall skin health by removing impurities and replenishing essential '
                                  'nutrients.'},
                         {'term': 'Stress Relief',
                          'text': 'The calming environment and gentle facial massage help ease tension, reduce '
                                  'stress, and promote a sense of full‑body relaxation.'},
                         {'term': 'Improved Circulation',
                          'text': 'Facial massage stimulates blood flow, enhancing oxygen and nutrient delivery to '
                                  'the skin. This supports a brighter complexion and encourages natural healing.'},
                         {'term': 'Detoxification',
                          'text': 'By clearing buildup from pores and removing dead skin cells, a facial detoxifies '
                                  'the skin, helping maintain clarity, balance, and a healthier barrier.'},
                         {'term': 'Enhanced Skin Texture',
                          'text': 'Regular treatments improve the skin’s texture and appearance by boosting '
                                  'softness, smoothness, and overall radiance.'},
                         {'term': 'Targeted Concerns',
                          'text': 'Customized serums and treatment steps address specific concerns such as dryness, '
                                  'sensitivity, acne, or signs of aging, supporting long‑term skin improvement.'}]},
              {'type': 'faq',
               'title': 'Facial FAQs',
               'intro': [],
               'items': [{'q': 'How much does a facial cost at Omega?',
                          'a': ['Our facials in Cincinnati range from $90 for the 45-minute Bearcat Facial to $199 '
                                'for the 90-minute Glass Skin Facial and the Advanced Sculpting Facial. Most '
                                '60-minute facials are $125 to $165. Chemical peels are $100 and $250.']},
                         {'q': 'Which facial is right for me?',
                          'a': ['If you want visible glow, start with the Glass Skin Facial. For a fully customized '
                                'treatment, book the Omega Signature Facial. Breakouts call for the Acne Facial, '
                                'redness and sensitivity for the Calm Skin Facial. Not sure? Book a skin care '
                                'consultation and we’ll build a plan with you.']},
                         {'q': 'What’s the best facial for Cincinnati winter skin?',
                          'a': ['Cold air outside and dry heat inside pull moisture from your skin. The Intense '
                                'Hydration Facial and the Skin Food Facial replenish and strengthen the skin '
                                'barrier, and the Calm Skin Facial soothes winter redness.']},
                         {'q': 'Where can I get a facial at Omega?',
                          'a': ['Every facial on this menu is offered at both spas: Omega OTR at 212 W 12th Street '
                                'in Over-the-Rhine (45202) and Omega West at 5981 Harrison Ave, Suite 4 (45248).']},
                         {'q': 'Do you offer facials for men?',
                          'a': ['Yes. The Gentleman’s Facial targets shaving irritation, clogged pores and rough '
                                'texture, and The Omega Man adds deep cleansing and sculpting for a sharper look.']},
                         {'q': 'How often should I get a facial?',
                          'a': ['Most skin does well with a facial every four to six weeks, about one full skin '
                                'cycle. Your esthetician will suggest a rhythm that fits your skin and goals.']}]},
              {'type': 'text',
               'title': 'Facials at both spas',
               'intro': ['Prefer one spa over the other? See what makes each one special:',
                         {'link': 'Facials in Over-the-Rhine at Omega OTR', 'href': '/facials-over-the-rhine'},
                         {'link': 'Facials on the West Side at Omega West', 'href': '/facials-west-side'}],
               'items': []}],
 'about_title': 'More About Facials',
 'path': '/facials',
 'seo_title': 'Facials in Cincinnati | Glass Skin, Peels & Sculpting | Omega',
 'desc': 'Luxury facials in Cincinnati at Omega OTR in Over-the-Rhine and Omega West. Glass Skin, signature, '
         'hydrating and acne facials, peels and sculpting from $90. Book online.'}
