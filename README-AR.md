# سلفني — نسخة الموبايل

التطبيق ده نفس تطبيق الويب بالظبط، ملف واحد (standalone) فيه الصور والفونتات جوّاه، ملفوف في هيكل Capacitor عشان يشتغل كتطبيق موبايل من غير سيرفر ومن غير نت.

## اللي في الفولدر

```
mobile/
  android/            مشروع أندرويد (Capacitor) — يفتح في Android Studio
  ios/                مشروع iOS (Capacitor) — يفتح في Xcode على ماك
  www/                الويب اللي بيتحط جوه التطبيق (index.html = standalone)
  pwa/                نسخة جاهزة للرفع على استضافة — تتضاف للشاشة الرئيسية على iOS
  capacitor.config.json
  package.json
sallefny-android-debug.apk   الأبلكيشن الجاهز للتركيب (بره الفولدر ده)
```

## أندرويد — التركيب

الأبلكيشن جاهز: `sallefny-android-debug.apk` (حوالي ٧ ميجا).

- **من الموبايل:** انقل الملف للموبايل، افتحه، ووافق على «تثبيت من مصادر غير معروفة» لما يطلبه النظام.
- **من الكمبيوتر (لو عندك adb):** `adb install sallefny-android-debug.apk`

بيانات الأبلكيشن: `com.sallefny.app` · نسخة `1.0.0` · أقل أندرويد مدعوم 22 (أندرويد 5.1) · بيشتغل على targetSdk 35.

## أندرويد — البناء من السورس

المطلوب: JDK 17، وأندرويد SDK فيه `platforms;android-35` و`build-tools;35.0.0`، وAndroid Studio Koala أو أحدث (أو سطر أوامر).

```bash
cd mobile
npm install
npx cap copy android
cd android
./gradlew assembleDebug
# الناتج: android/app/build/outputs/apk/debug/app-debug.apk
```

النسخة اللي في الفولدر اتبنت بـ Gradle 8.7 و Android Gradle Plugin 8.6.0 و compileSdk 35. التمبليت الأصلي لـ Capacitor بييجي على compileSdk 34؛ لو رجّعته لـ 34 لازم تنزّل `platforms;android-34` كمان.

ملاحظة: إذن الإنترنت (`android.permission.INTERNET`) جاي من تمبليت Capacitor عشان السيرفر الداخلي بتاعه (`https://localhost`)، والتطبيق نفسه مش بيطلب أي حاجة من الشبكة.

## iOS — محتاج ماك

مفيش IPA هنا، ومستحيل يتبني من غير ماك. اللي موجود مشروع Capacitor كامل جاهز:

1. على ماك: Xcode 15 أو أحدث، وCocoaPods.
2. `cd mobile && npm install && npx cap copy ios`
3. افتح `mobile/ios/App/App.xcworkspace` (مش `App.xcodeproj`).
4. من تبويب Signing & Capabilities اختار الـ Team بتاعك (Apple ID عادي يكفي للتشغيل على جهازك).
5. شغّل على محاكي أو آيفون موصول.

مهم: الفولدرين `ios/App/App/public` و`android/app/src/main/assets/public` (الويب اللي جوه التطبيق) مش متحطوطين في الأرشيف عشان الحجم؛ الأمر `npx cap copy ios` (أو `npx cap copy android`) هو اللي بيولّدهم. لو فتحت المشروع أو بنيته قبل ما تشغّله، الشاشة هتطلع فاضية.

اسم الأبلكيشن على الشاشة: «سلفني» · Bundle ID: `com.sallefny.app`. الأيقونة وشاشة البداية (بالأصفر بتاع البراند) متحطين في `Assets.xcassets`.

## iOS — من غير ماك: نسخة الويب على الشاشة الرئيسية

الفولدر `mobile/pwa` جاهز يترفع زي ما هو على أي استضافة ملفات ثابتة (GitHub Pages، Netlify، Cloudflare Pages، أي سيرفر عندك). لازم **HTTPS** عشان الـ service worker يشتغل.

بعد الرفع، من سفاري على الآيفون: زر المشاركة ← «إضافة إلى الشاشة الرئيسية». هيتفتح ملء الشاشة من غير شريط سفاري، وبيشتغل من غير نت بعد أول فتح، لأن الـ service worker بيخزّن الأبلكيشن والصور والفونتات.

## إيه اللي اتأكدت منه فعلاً

- الـ APK اتبنى واتوقّع (توقيع debug)، والتحقق منه بـ `aapt2` طلع: الباكدج `com.sallefny.app`، النسخة `1.0.0`، اسم الأبلكيشن «سلفني»، minSdk 22، targetSdk 35.
- الأصول جوه الـ APK: `assets/public/index.html` بحجم ٢.٦ ميجا (الصور والفونتات جوّاه)، والأيقونات في `res/mipmap-*` بكل الكثافات + الأيقونة التكيّفية (adaptive) بخلفية صفراء.
- الـ PWA: اترفع على سيرفر محلي، اتفتح، الـ service worker سجّل وخزّن، وبعدين **قفلت السيرفر** وفتحت الصفحة تاني — التطبيق فتح كامل بالصور والفونتات. يعني شغال أوفلاين بجد.
- ملف `manifest.webmanifest` صالح، والأيقونات ١٩٢ و٥١٢ وmaskable وapple-touch-icon موجودين.

## إيه اللي ماقدرتش أتأكد منه

- **مفيش إيموليتور هنا** (السيرفر من غير KVM)، فماشفتش التطبيق شغال على أندرويد حقيقي. اللي اتأكدت منه هو إن الـ APK مبني صح وموقّع وفيه الأصول، وإن نفس الـ HTML بيرندر من غير سيرفر (اختبرته في متصفح على ملف محلي).
- **مفيش ماك ولا Xcode**، فمشروع iOS ماتبناش ولا اتشغّل هنا. الملفات بس متولّدة من تمبليت Capacitor الرسمي.
- شاشة البداية والأيقونة اتولدوا من شيت البراند (١٢٨٠×٧٢٠)، فحدّة الأيقونة محدودة بدقة الشيت الأصلي.

## لو الويب اتغيّر

```bash
node tools/build-standalone.js   # يعيد بناء الملف الواحد
node tools/build-pwa.js          # يعيد بناء فولدر pwa
python3 tools/gen-icons.py       # يعيد توليد الأيقونات وشاشة البداية من شيت البراند
cd mobile && npx cap copy android && npx cap copy ios
cd android && ./gradlew assembleDebug
```

## طريق من غير ماك: IPA من GitHub Actions

الفكرة: GitHub بيوفّر لك ماك مجاني على السحابة (macOS runner) يبني المشروع ويديك ملف IPA تنزّله وتوقّعه على جهازك بحساب Apple عادي. مفيش فلوس، ومفيش بطاقة، ومفيش جهاز ماك عندك.

**١) حساب وريبو — وترتيب الفولدرات مهم**

اعمل حساب على github.com (مجاني) وريبو جديد (Private أو Public، الاتنين بيشتغلوا).

القاعدة الوحيدة: **جذر الريبو = محتويات فولدر `mobile` نفسه**، مش الفولدر. يعني أول مستوى في الريبو لازم يبان فيه:

```
package.json        package-lock.json      capacitor.config.json
www/                ios/                   android/               pwa/
.github/workflows/build-ios-ipa.yml
```

لو رفعت الفولدر زي ما هو، هتلاقي `mobile/package.json` جوه فولدر، وساعتها `npm ci` و`ios/App/Podfile` مش هيتلاقوا والبيلد هيفشل من أول خطوة. فيه سكربت بيأكد على ده في آخر الـ README.

طريقتين للرفع:
- **من الموقع (الأسهل):** Add file ← Upload files، وافتح فولدر `mobile` واسحب **اللي جواه** (مش الفولدر) للصفحة. `node_modules` لو موجود استبعده.
  - `.github` فولدر مخفي، ومتصفحات الويندوز والماك ساعات بتخبّيه. لو مش ظاهر مع الرفع، اعمله من الموقع: Add file ← Create new file، واكتب في خانة الاسم `.github/workflows/build-ios-ipa.yml`، والصق محتوى الملف اللي في الأرشيف، واضغط Commit.
- **من الكمبيوتر:** جوّه فولدر `mobile`: `git init` ثم `git add .` ثم `git commit -m "sallefny"` ثم `git remote add origin <لينك الريبو>` ثم `git push -u origin main`.

**٢) شغّل البيلد**
- الوركفلو في `.github/workflows/build-ios-ipa.yml`، وبيشتغل أوتوماتيك على كل push على `main`، أو يدوي من تبويب Actions ← «iOS unsigned IPA» ← Run workflow.
- البيلد بياخد تقريبًا ١٠–٢٠ دقيقة أول مرة (بعدها أسرع بفضل الكاش).
- الماكينة والـ Xcode مثبّتين في الوركفلو: `runs-on: macos-15` و`/Applications/Xcode_16.4.app`. الأرقام دي متأكد منها من صفحة GitHub الرسمية لصور الماكينات يوم ١٧ ديسمبر ٢٠٢٦: صورة `macos-14` اتقفلت خلاص، و`macos-15` فيها Xcode 16.4 كافتراضي. لو حبيت أحدث: `macos-26` فيها `Xcode_26.6.app`، بس بدّل الاتنين مع بعض (اسم الصورة ومسار الـ Xcode).

**٣) نزّل الـ IPA**
- من صفحة الـ run، تحت قسم Artifacts، نزّل `Sallefny-unsigned-ipa` (فيه ملف `Sallefny-unsigned.ipa`).

**٤) ركّبه على الآيفون من ويندوز بـ Sideloadly**

الخطوة دي محتاجة **كمبيوتر ويندوز** (أو لينكس). لو مفيش ويندوز كمان، الـ IPA هيتنزّل لكن مفيش طريقة تركّبه، وساعتها المسار العملي هو «نسخة الويب على الشاشة الرئيسية» تحت — نفس الشكل ونفس الشغل من غير توقيع ولا كمبيوتر.

- نزّل Sideloadly من sideloadly.io على الويندوز، ووصّل الآيفون بالكابل.
- افتح Sideloadly، اختار ملف الـ IPA، واكتب Apple ID بتاعك (حساب عادي مجاني، مش محتاج حساب مطوّر مدفوع).
- اضغط Start، ولو طلب منك الباسورد اكتبه (بيتبعت لسيرفرات Apple للتوقيع بس).
- على الآيفون: Settings ← General ← VPN & Device Management ← ثق في المطوّر (اسم Apple ID بتاعك).
- على iOS 16 وأحدث: Settings ← Privacy & Security ← Developer Mode ← شغّله وأعد تشغيل الجهاز.

**٥) اللي لازم تعرفه عن التوقيع المجاني**
- التوقيع المجاني بيقعد **٧ أيام** بس. بعدها الأبلكيشن بيقفل، وتعيد التوقيع من Sideloadly تاني (نفس الخطوة ٤، من غير ما تعيد البيلد).
- أقصى ٣ أبلكيشنات موقّعة بنفس الحساب في نفس الوقت.
- التطبيق ده مش محتاج إنترنت ولا سيرفر، فمفيش مشكلة إنه بيشتغل أوفلاين بعد التوقيع.

## طريق الماك (لو حد عنده ماك) — ٣ أوامر

```bash
cd mobile && npm install && npx cap copy ios
cd ios/App && pod install
open App.xcworkspace   # بعدها: اختار Team من Signing & Capabilities واضغط Run
```

## إيه اللي متأكد منه في الوركفلو وإيه اللي لأ

- **متأكد منه:** ملف الـ YAML بيقرا صح (اتأكدت منه بمحلل YAML)، وملف `ExportOptions.plist` بيقرا صح، والخطوات مكتوبة على نفس أسماء الملفات اللي في المشروع: `App.xcworkspace`، والـ scheme اسمه `App`، والـ Podfile موجود في `ios/App`، وكل المسارات اللي الوركفلو بيشاور عليها موجودة في نفس المكان اللي دليل الرفع بيقول عليه.
- **متأكد منه كمان:** أسماء صورة الماكينة وإصدار Xcode اللي في الوركفلو موجودة فعلاً في صفحة GitHub الرسمية لصور الماكينات (اتقرأت يوم ١٧ ديسمبر ٢٠٢٦)، وصورة `macos-14` اللي كانت قبل كده اتقفلت.
- **مش متأكد منه:** الوركفلو **ماتشغّلش** ولا مرة، لأن مفيش ماك هنا ومفيش حساب GitHub مربوط. مش بوعدك إنه هيطلع IPA من أول محاولة.
- **أكتر ٣ حاجات متوقعة تحتاج تعديل أول تشغيل:**
  1. **التوقيع:** لو الـ runner رفض البيلد بسبب signing، اتأكد إن الـ flags `CODE_SIGNING_ALLOWED=NO` وصلت (في الخطوة دي بالذات)، أو غيّر `-configuration Release` لـ `Debug` مؤقتًا.
  2. **اسم الـ scheme:** لو ظهر `xcodebuild: error: The workspace ... does not contain a scheme named "App"`، اعمل `xcodebuild -list -workspace App.xcworkspace` وبدّل `-scheme App` بالاسم اللي هيطلع.
  3. **إصدار Xcode أو صورة الماكينة:** لو ظهر `::error:: /Applications/Xcode_16.4.app not found`، الوركفلو بيطبع كل الـ Xcode الموجود على الصورة قبل ما يقف، فبدّل `XCODE_APP` في أعلى الملف بالمسار اللي اتطبع. ولو جيت تُحدّث الصورة بعدين، غيّر `runs-on` و`XCODE_APP` مع بعض — كل ماكينة ليها إصدارات Xcode مختلفة.
- **الـ IPA اللي بيطلع unsigned**: مش هيتثبت لوحده، لازم Sideloadly أو Xcode يعيدوا توقيعه. ده مقصود، عشان مايحتاجش شهادة Apple مدفوعة.

## تأكد إن الترتيب صح قبل ما ترفع

قبل ما ترفع، شغّل السكربت ده **من جوه فولدر `mobile`**:

```bash
bash tools/check-layout.sh
```

بيتأكد إن كل المسارات اللي الوركفلو بيستخدمها موجودة في نفس المستوى: `package-lock.json`، `www/index.html`، `ios/App/Podfile`، `ios/App/App.xcworkspace`، والوركفلو نفسه في `.github/workflows/`. لو طلع `MISSING` يبقى اللي هترفعه مش جذر الريبو الصح.
