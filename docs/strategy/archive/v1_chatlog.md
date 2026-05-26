ChatGPT




這是 XQ 截圖 分別是指哪一個

已思考幾秒鐘
一句話先講白：這段程式其實不是一套策略，而是三個訊號模組硬接在一起：法人買超、籌碼集中度、箱型支撐壓力；如果要放在 XQ 上，最重要的是先把「訊號層級」跟 plot 編號整理乾淨，不然圖上會混在一起。

一、整體分層：這段程式其實有三套系統
你貼的程式可以拆成三層：

Layer 1：法人方向
Layer 2：籌碼集中度 / 市場買賣力
Layer 3：箱型結構 / 支撐壓力
這三層本質不同。

層級	模組	看什麼	功能定位
Layer 1	外資 / 投信買超	法人是否站在買方	籌碼方向
Layer 2	多方籌碼占比	買超力量相對於有效成交量	籌碼強度
Layer 3	箱子戰法	價格壓力與支撐	價格結構
所以它不是單純「技術指標」。

它比較像：

籌碼面 + 價格結構 的複合型觀察器。

二、第一套：法人買超訊號
原始碼：

if barfreq<> "D" then raiseruntimeerror("僅適用日線");
settotalbar(20+1);//不包括今日k

if GetField("外資買賣超")>0 then
    plot1(low,"外資買超")
else
    plot2(low,"外資買超");

if GetField("投信買賣超")>0 then 
    plot3(low,"投信買超");

if GetField("外資買賣超")>0 and GetField("投信買賣超")>0 then 
    plot4(low,"同步買超");
這層在看什麼？
1. 外資買超
GetField("外資買賣超") > 0
意思是：

外資今天買進張數大於賣出張數。

白話就是：

外資今天偏多。

2. 投信買超
GetField("投信買賣超") > 0
意思是：

投信今天買進張數大於賣出張數。

投信買超在台股有時候很重要，尤其是：

中小型股

投信作帳股

季底行情

波段趨勢股

3. 外資 + 投信同步買超
GetField("外資買賣超") > 0 
and GetField("投信買賣超") > 0
這個訊號比單一法人買超更強。

因為它代表：

兩組主要法人同時站在買方。

可以理解成：

外資買超 = 外資偏多
投信買超 = 投信偏多
同步買超 = 法人共識偏多
第一層的圖上意義
Plot	名稱	意義
plot1	外資買超	外資今日買超
plot2	外資買超	外資未買超或賣超
plot3	投信買超	投信今日買超
plot4	同步買超	外資與投信同步買超
Code Review：這裡有一個問題
這段：

if GetField("外資買賣超")>0 then
    plot1(low,"外資買超")
else
    plot2(low,"外資買超");
plot1 跟 plot2 都叫 "外資買超"。

這會造成 XQ 圖例上不好辨識。

建議改成：

if GetField("外資買賣超") > 0 then
    plot1(low, "外資買超")
else
    plot2(low, "外資未買");
不然你畫面上會看到兩個都叫外資買超。

很容易亂掉。

三、第二套：一日多 / 一日空
原始碼：

value2=GetField("外資買賣超","D");
value3=GetField("投信買賣超","D");
value4=getField("自營商自行買賣買賣超");
value5=getField("綜合前十大券商買賣超張數", "D");
value6=getField("關鍵券商買賣超張數", "D");
value7=getField("官股券商買賣超張數", "D");
value8=GetField("地緣券商買賣超張數", "D");

value9=volume-GetField("現股當沖張數","D")-GetField("資券互抵張數");//當日淨交易張數

if value9<>0 then 
    value10=(value2+value3+value4+value5+value6+value7+value8)/value9
else
    value9=value9[1];

if value10>0 then
    plot5(high,"一日多")
else
    plot6(high,"一日空");
這層在看什麼？
這段比第一層更進一步。

第一層只是問：

法人今天有沒有買？

第二層問的是：

所有主要籌碼力量加總之後，相對於有效成交量，到底偏多還偏空？

value2 ~ value8 是籌碼買賣超
變數	來源	意義
value2	外資買賣超	外資今日買賣力
value3	投信買賣超	投信今日買賣力
value4	自營商自行買賣買賣超	自營商自營部位
value5	綜合前十大券商買賣超張數	大券商整體買賣力
value6	關鍵券商買賣超張數	特定關鍵券商買賣力
value7	官股券商買賣超張數	官股券商買賣力
value8	地緣券商買賣超張數	地緣券商買賣力
這裡本質上是在算：

主力與法人籌碼總買賣超
value9：當日淨交易張數
value9 = volume 
         - GetField("現股當沖張數","D")
         - GetField("資券互抵張數");
這句很重要。

它不是直接用成交量，而是扣掉：

現股當沖張數

資券互抵張數

所以它想估的是：

真正比較可能留下來的有效交易量。

也就是：

當日淨交易張數 = 總成交量 - 當沖 - 資券互抵
這個概念滿有意思。

因為當沖量很多時，表面成交量很大，但很多籌碼其實沒有留下來。

value10：籌碼多空比例
value10 = 
(value2+value3+value4+value5+value6+value7+value8) / value9
白話：

主要法人與券商的買賣超，占當日有效成交量的比例。

如果：

value10 > 0
代表主力籌碼偏買方，所以畫：

plot5(high,"一日多");
如果：

value10 <= 0
代表主力籌碼偏賣方，所以畫：

plot6(high,"一日空");
第二層的圖上意義
Plot	名稱	意義
plot5	一日多	今日籌碼合力偏多
plot6	一日空	今日籌碼合力偏空
Code Review：這裡有兩個問題
問題 1：value9 = 0 時，處理邏輯怪怪的
你現在寫：

if value9<>0 then 
    value10=(...)/value9
else
    value9=value9[1];
問題是：

如果 value9 = 0，你只是把 value9 改成昨天的，但沒有重新計算 value10。

比較合理是：

if value9 = 0 then 
    value9 = value9[1];

if value9 <> 0 then
    value10 = (value2+value3+value4+value5+value6+value7+value8) / value9;
這樣才真的有處理除以零的問題。

問題 2：getField 頻率不一致
這行沒有指定 "D"：

value4=getField("自營商自行買賣買賣超");
其他很多都有指定 "D"。

建議統一：

value4 = GetField("自營商自行買賣買賣超", "D");
不然在某些情境下，欄位頻率可能會造成理解混亂。

四、第三套：箱子戰法
原始碼：

// 作者: Mark Wu
// 箱子戰法
// 版本: 20210427

settotalbar(60);

// 輸入設定
input: 
    _period(60, "天數");

// 變數宣告
variable:
    _high(0),
    _low(0),
    _ub(0),
    _lb(0);

// 計算高低點，只看實體K棒
if Close >= Open then
begin
    _high = Close;
    _low = Open;
end else
begin
    _high = Open;
    _low = Close;
end;

// 初始支撐與壓力值
_ub = SwingHigh(_high, _period, 2, 1, 1);
_lb = SwingLow(_low, _period, 2, 1, 1);

// 畫出支撐與壓力線
plot1(_ub, "壓");
plot2(_lb, "撐");
這層在看什麼？
這段是價格結構。

它不是看法人，也不是看動能，而是在找：

最近的實體 K 壓力區
最近的實體 K 支撐區
為什麼只看實體 K？
這段：

if Close >= Open then
begin
    _high = Close;
    _low = Open;
end else
begin
    _high = Open;
    _low = Close;
end;
意思是：

如果是紅 K：

實體高點 = close
實體低點 = open
如果是黑 K：

實體高點 = open
實體低點 = close
所以它刻意不看影線。

這背後的想法是：

影線可能只是盤中雜訊，實體才代表市場真正接受的價格區間。

這個設計不錯。

SwingHigh / SwingLow 的意義
_ub = SwingHigh(_high, _period, 2, 1, 1);
_lb = SwingLow(_low, _period, 2, 1, 1);
可以理解成：

函數	意義
SwingHigh	找出近期重要實體高點，作為壓力
SwingLow	找出近期重要實體低點，作為支撐
所以最後：

plot1(_ub, "壓");
plot2(_lb, "撐");
就是把箱子上下緣畫出來。

第三層的圖上意義
Plot	名稱	意義
plot1	壓	箱型上緣 / 壓力
plot2	撐	箱型下緣 / 支撐
五、最重要的問題：plot1、plot2 被重複使用
你前面第一套策略已經用了：

plot1(low,"外資買超")
plot2(low,"外資買超")
但箱子戰法又用了：

plot1(_ub, "壓")
plot2(_lb, "撐")
這會發生衝突。

在同一個腳本裡：

plot1 只能代表一條序列。

所以如果你把三套直接貼在同一個腳本，plot1、plot2 會互相覆蓋或造成圖示設定混亂。

這是你現在最需要整理的地方。

六、建議的 Plot 編號分層
我會建議你這樣規劃。

Layer 1：法人方向，放在低點
Plot	名稱	位置
plot1	外資買超	low
plot2	外資賣超	low
plot3	投信買超	low
plot4	外投同步買超	low
Layer 2：籌碼強度，放在高點
Plot	名稱	位置
plot5	一日多	high
plot6	一日空	high
Layer 3：箱型結構，用線圖
Plot	名稱	位置
plot7	壓力	_ub
plot8	支撐	_lb
這樣圖上就會乾淨很多：

低點附近：法人買超訊號
高點附近：一日多空訊號
K 線附近：箱型支撐壓力線
比較像一個完整的作戰儀表板。

七、結構化後的版本
你可以改成這樣。

if barfreq <> "D" then 
    raiseruntimeerror("僅適用日線");

settotalbar(120);

// ==============================
// Input
// ==============================
input:
    _period(60, "箱型天數");

// ==============================
// Variables
// ==============================
variable:
    foreign_buy(0),
    trust_buy(0),
    dealer_buy(0),
    top_broker_buy(0),
    key_broker_buy(0),
    gov_broker_buy(0),
    geo_broker_buy(0),
    net_volume(0),
    chip_ratio(0),
    body_high(0),
    body_low(0),
    box_upper(0),
    box_lower(0);

// ==============================
// Layer 1：法人買賣超
// ==============================
foreign_buy = GetField("外資買賣超", "D");
trust_buy   = GetField("投信買賣超", "D");

if foreign_buy > 0 then
    plot1(low, "外資買超")
else
    plot2(low, "外資賣超");

if trust_buy > 0 then 
    plot3(low, "投信買超");

if foreign_buy > 0 and trust_buy > 0 then 
    plot4(low, "外投同步");

// ==============================
// Layer 2：籌碼合力多空
// ==============================
dealer_buy      = GetField("自營商自行買賣買賣超", "D");
top_broker_buy  = GetField("綜合前十大券商買賣超張數", "D");
key_broker_buy  = GetField("關鍵券商買賣超張數", "D");
gov_broker_buy  = GetField("官股券商買賣超張數", "D");
geo_broker_buy  = GetField("地緣券商買賣超張數", "D");

net_volume = volume 
             - GetField("現股當沖張數", "D")
             - GetField("資券互抵張數", "D");

if net_volume = 0 then
    net_volume = net_volume[1];

if net_volume <> 0 then
begin
    chip_ratio = (
        foreign_buy 
        + trust_buy 
        + dealer_buy 
        + top_broker_buy 
        + key_broker_buy 
        + gov_broker_buy 
        + geo_broker_buy
    ) / net_volume;
end;

if chip_ratio > 0 then
    plot5(high, "一日多")
else
    plot6(high, "一日空");

// ==============================
// Layer 3：箱型支撐壓力
// ==============================

// 只看實體 K，不看影線
if close >= open then
begin
    body_high = close;
    body_low = open;
end
else
begin
    body_high = open;
    body_low = close;
end;

box_upper = SwingHigh(body_high, _period, 2, 1, 1);
box_lower = SwingLow(body_low, _period, 2, 1, 1);

plot7(box_upper, "壓力");
plot8(box_lower, "支撐");
八、這三套訊號應該怎麼一起解讀？
這才是重點。

它們不是平等關係。

應該有主從順序。

1. 箱子戰法是「戰場地圖」
先看：

plot7(box_upper, "壓力");
plot8(box_lower, "支撐");
這是在回答：

現在股價在箱子哪裡？

位置	解讀
靠近支撐	低風險觀察區
箱體中間	沒有明顯優勢
靠近壓力	追價風險高
突破壓力	可能進入新趨勢
跌破支撐	結構轉弱
2. 法人買超是「誰在推」
接著看：

外資買超
投信買超
同步買超
這是在回答：

有沒有人在買？

尤其是同步買超：

foreign_buy > 0 and trust_buy > 0
比單一外資買超更有參考價值。

3. 一日多空是「買盤力道夠不夠」
最後看：

chip_ratio > 0
這是在回答：

法人與主力買盤，相對於有效成交量，是不是偏多？

這比單看買超更好。

因為同樣買超 1,000 張：

情境	意義不同
成交量 2,000 張	很強
成交量 100,000 張	影響很小
所以 chip_ratio 是強度概念。

九、最好的交易解讀順序
我會建議你這樣看：

箱型位置 → 是否突破 → 法人是否買 → 籌碼合力是否偏多
也就是：

偏多訊號
股價接近支撐或突破壓力
+ 外資 / 投信買超
+ 一日多
更強的是：

突破箱頂
+ 外資投信同步買超
+ 一日多
這種才比較像真正的攻擊訊號。

偏空訊號
跌破箱底
+ 外資未買或賣超
+ 一日空
這種就要小心。

容易誤判的訊號
箱體中間
+ 一日多
這不一定強。

因為價格還沒有到關鍵位置。

這很像：

有人在推車，但車還沒衝出停車場。

不要太早興奮。

十、如果接到你前一套 KD / RSI / MACD 策略，怎麼整合？
你前一套是：

動能層
這一套是：

籌碼層 + 價格結構層
完整架構應該是四層：

層級	功能	代表訊號
Layer 1	價格結構	箱型支撐壓力
Layer 2	籌碼方向	外資、投信買超
Layer 3	籌碼強度	一日多 / 一日空
Layer 4	技術動能	KD、RSI、MACD
這樣會比只看動能健康很多。

因為它回答了四個問題：

價格在哪裡？
誰在買？
買得夠不夠？
動能有沒有跟上？
這才比較像完整盤勢判斷。

十一、我會怎麼設計 XQ 圖示樣式？
建議如下。

Plot	名稱	建議顏色	建議樣式	意義
plot1	外資買超	黃色	▲	外資偏多
plot2	外資賣超	灰色	▼	外資偏空
plot3	投信買超	藍色	▲	投信偏多
plot4	外投同步	紅色	▲	法人共振
plot5	一日多	綠色	●	籌碼合力偏多
plot6	一日空	橘色	●	籌碼合力偏空
plot7	壓力	紅色	線	箱頂壓力
plot8	支撐	綠色	線	箱底支撐
圖上就會有語意：

下面三角形：法人訊號
上面圓點：籌碼強弱
水平線：支撐壓力
十二、Code Review 總結
目前問題
問題	影響
plot1、plot2 重複使用	圖示混亂
多個 settotalbar()	容易覆蓋認知，建議只留最大需求
value9 = 0 處理不完整	value10 可能沒有更新
部分 GetField() 沒指定 "D"	頻率一致性不足
Plot 名稱重複	XQ 圖例不好辨識
沒有明確分層註解	後續維護困難
建議修正方向
修正項目	建議
settotalbar	統一用 settotalbar(120)
Plot 編號	法人 1-4，籌碼 5-6，箱型 7-8
變數命名	不要用 value2，改成 foreign_buy 這種語意名稱
訊號名稱	外資買超 / 外資賣超分開
籌碼比率	chip_ratio 明確化
箱型線	用 box_upper、box_lower
五歲小孩都懂的版本
你可以把這套想成在看一場球賽。

模組	像什麼
箱子戰法	球場邊界在哪裡
外資 / 投信買超	哪些大人開始幫忙推
一日多 / 一日空	今天整體是在進攻還是防守
KD / RSI / MACD	球跑得快不快
所以不要只看球跑很快。

你還要看：

球是不是快進球門？有沒有隊友一起推？有沒有真的突破防線？

這才有用。

三個口訣記憶
1. 箱子看位置
先知道價格在支撐、壓力，還是箱體中間。

2. 法人看方向
外資、投信同步買，比單一買超更有力。

3. 籌碼看強度
買超要除以有效成交量，才知道是真的強，還是只是看起來強。


層級	功能	代表訊號
Layer 1	價格結構	箱型支撐壓力
Layer 2	籌碼方向	外資、投信買超
Layer 3	籌碼強度	一日多 / 一日空
Layer 4	技術動能	KD、RSI、MACD

應該分 四個模組
分別給我程式碼

繪圖樣式 怎麼呈現?

XQ 怎麼呈現 結構分
法人分
籌碼分
動能分
總分 的繪圖樣式

XQ 的繪圖樣式設定可以直接寫在腳本中?


已思考 9s
一句話先講白：XQ 腳本主要負責「算出要畫什麼」，繪圖樣式多半還是要在 XQ 介面手動設定；腳本可以設定 Plot 名稱、是否預設顯示，但不能完整指定顏色、線型、座標軸樣式。

1. XQ 腳本可以控制什麼？
根據 XQ 的 Plot 語法，指標腳本可以用 Plot / Plot1 / Plot2 產生繪圖序列，並指定：

可控制項目	是否可在腳本中設定
Plot 數值	可以
Plot 編號	可以
Plot 名稱	可以
是否提供勾選顯示	可以，透過 checkbox
顏色	通常要在介面設定
線型 / 點型 / 柱狀 / 三角形	通常要在介面設定
主圖 / 副圖座標軸	通常要在介面設定
線寬 / 虛線	通常要在介面設定
XQ 官方文件列出的 Plot 語法主要是這幾種：Plot(輸出序號, 指標數值)、Plot(輸出序號, 指標數值, 繪圖序列名稱)，以及帶 checkbox 的版本；它的定位是「產生指標腳本的繪圖數列」。

2. 你可以在腳本裡這樣寫
例如副圖分數版可以寫成：

plot1(structure_score, "結構分", checkbox:=0);
plot2(direction_score, "法人分", checkbox:=0);
plot3(chip_score, "籌碼分", checkbox:=0);
plot4(momentum_score, "動能分", checkbox:=1);
plot5(total_score, "總分", checkbox:=1);

plot6(strong_buy_threshold, "強多線", checkbox:=1);
plot7(warning_threshold, "警告線", checkbox:=1);
plot8(0, "零軸", checkbox:=1);
這裡的意思是：

Plot	名稱	預設顯示
plot1	結構分	不顯示
plot2	法人分	不顯示
plot3	籌碼分	不顯示
plot4	動能分	顯示
plot5	總分	顯示
plot6	強多線	顯示
plot7	警告線	顯示
plot8	零軸	顯示
這樣你平常只看：

動能分 + 總分 + 強多線 + 警告線 + 零軸
要檢討時再把：

結構分 / 法人分 / 籌碼分
打開。

這樣畫面比較乾淨。

3. XQ 繪圖樣式還是建議在介面設定
XQ 官方部落格提到，自訂指標可以在指標設定對話框中調整「參數、繪圖樣式、座標範圍」。

也就是說，實務流程通常是：

腳本：定義 plot1 ~ plot8 是什麼
介面：設定 plot1 ~ plot8 怎麼畫
這點很重要。

你不要期待腳本像 TradingView Pine Script 那樣直接完整控制顏色、線寬、樣式。

4. 那可以在腳本中指定顏色嗎？
這裡要保守一點說：一般 Plot 語法本身沒有完整樣式控制能力。

XQ 討論區也有人問過「能否在 XScript 裡設定繪圖樣式」，回覆脈絡是：目前主要仍需透過介面設定，Plot 可產生序列，但樣式、座標軸等仍有限制。

另外，XQ 近年有增加一些繪圖相關函數，例如 PlotLine、PlotFill、PlotK 等；但它們偏向「畫線、填色、K棒」這類繪圖能力，不等於可以完整控制每個 Plot 的 UI 樣式。XQ 文件也說 PlotLine 可以畫線或線段，樣式選擇仍與一般 Plot 的繪圖樣式設定有關。

5. 你的副圖分數版，我建議這樣設計
腳本中控制顯示權重
// 診斷分數：預設隱藏
plot1(structure_score, "結構分", checkbox:=0);
plot2(direction_score, "法人分", checkbox:=0);
plot3(chip_score, "籌碼分", checkbox:=0);

// 核心觀察：預設顯示
plot4(momentum_score, "動能分", checkbox:=1);
plot5(total_score, "總分", checkbox:=1);

// 門檻線：預設顯示
plot6(strong_buy_threshold, "強多線", checkbox:=1);
plot7(warning_threshold, "警告線", checkbox:=1);
plot8(0, "零軸", checkbox:=1);
XQ 介面中手動設定樣式
Plot	名稱	建議樣式
plot1	結構分	細線、淡藍、預設隱藏
plot2	法人分	細線、淡紫、預設隱藏
plot3	籌碼分	柱狀、淡綠、預設隱藏
plot4	動能分	階梯線、紅色、顯示
plot5	總分	粗線、深藍或黑色、顯示
plot6	強多線	水平線、紅色虛線、顯示
plot7	警告線	水平線、橘色虛線、顯示
plot8	零軸	水平線、灰色、顯示
6. 最實用的做法
我會建議你採用這個工作流：

第一步：腳本內固定 Plot 編號與名稱
第二步：用 checkbox 控制預設顯示 / 隱藏
第三步：第一次加入圖表後，在 XQ 介面手動設定樣式
第四步：之後複製這個指標設定，不要每次重新調
這是目前比較實際的方式。

7. 最小可用版本
你可以直接把分數版的 Plot 區塊改成這樣：

// =====================================================
// Plot：副圖分數
// 設計原則：平常只看「動能分、總分、門檻線」
// =====================================================

// 診斷層：預設不顯示
plot1(structure_score, "結構分", checkbox:=0);
plot2(direction_score, "法人分", checkbox:=0);
plot3(chip_score, "籌碼分", checkbox:=0);

// 決策層：預設顯示
plot4(momentum_score, "動能分", checkbox:=1);
plot5(total_score, "總分", checkbox:=1);

// 門檻線：預設顯示
plot6(strong_buy_threshold, "強多線", checkbox:=1);
plot7(warning_threshold, "警告線", checkbox:=1);
plot8(0, "零軸", checkbox:=1);
總結
XQ 腳本可以決定「畫哪幾條線、叫什麼名字、預設要不要勾選顯示」；但顏色、線型、柱狀、三角形、座標軸這些繪圖樣式，通常還是要在 XQ 介面設定。

最好的設計不是硬塞樣式進腳本，而是：

腳本負責訊號邏輯，XQ 介面負責視覺樣式。


重新給我完整腳本 主副圖都要 還有設定風格

6ae36975-b5ee-4b1e-a0ae-b9796ad3d5e1.png
圖上是根據這套戰法 的視覺化

風險控管

風控項目	建議
停損	跌破箱底或前波低點
停利	接近箱頂、爆量長上影、總分轉弱
部位	強多可提高觀察權重，但仍需分批
追價	壓力附近不要盲追
檢討	每次強多後觀察 3~5 日是否延續

是否缺乏視覺化訊號 我希望可以做到 看圖就知道 何時 賣出 買進 等等

2cde4a59-1c61-4817-80c9-61351821b1f1.png
c64df3b5-85cd-4d1e-ac69-943e18f1a642.png
後面k棒的指標都沒算到  怎麼設定

已思考 28s
一句話先講白：你現在不是「後面 K 棒沒算到」，比較像是 XQ 的「XS 指標計算範圍」與腳本裡的 settotalbar(120)、狀態機 in_position 沒有吃到足夠前史，導致部分訊號沒有被延續計算。

從你截圖看，主圖右側最新 K 棒有價格，但有些執行訊號像「執行續抱 N/A」沒有延續。這通常不是繪圖樣式問題，而是 計算範圍 / 狀態保存 / 指標暖機資料不足 的問題。

1. 先改 XQ 設定：XS 指標計算範圍
你現在這裡是：

XS指標計算範圍：
日線以上 1000 筆
我建議先改成：

日線以上 3000 筆
或至少：

日線以上 2000 筆
原因是你這套指標不是單純 MA，而是有：

SwingHigh(..., 60, ...)

SwingLow(..., 60, ...)

GetField() 法人籌碼資料

total_score[1]

momentum_score[1]

in_position 狀態機

買進後才會有續抱、加碼、減碼、停利、賣出

所以它需要夠長的歷史資料，才知道：

前面有沒有買進？現在是不是仍在持倉？

2. XQ 介面設定建議
在你截圖的這個位置：

XS指標計算範圍
☑ 日線以上 1000 筆
請改成：

☑ 日線以上 3000 筆
不要選日期那個，先用「筆數」比較穩。

建議設定表
設定項目	建議值
資料頻率	日線圖
XS 指標計算範圍	日線以上
筆數	3000
分鐘近幾月	不用管，日線策略不靠這個
保留空間	5～10 根 K 棒都可以
3. 腳本裡的 settotalbar(120) 建議改大
你目前主圖腳本是：

settotalbar(120);
我建議改成：

settotalbar(300);
更保守可以：

settotalbar(500);
原因是 box_period = 60，但你不是只算箱型。你還需要讓狀態機有時間形成：

買進 → 續抱 → 加碼 → 減碼 → 賣出
如果前面資料太少，XQ 可能沒有辦法從前面的買進訊號開始推演到現在。

4. 你現在最可能遇到的核心問題：in_position 沒有被建立
你腳本裡這段：

if in_position = 0 then
begin
    if signal_buy = 1 then
    begin
        in_position = 1;
        entry_price = close;
    end;
end
else
begin
    if signal_stoploss = 1 or signal_sell = 1 then
    begin
        in_position = 0;
        entry_price = 0;
    end;
end;
這代表：

一定要先在計算範圍內出現 signal_buy，後面才會有 執行續抱 / 加碼 / 減碼 / 停利 / 賣出 / 停損。

如果 XQ 計算範圍沒有涵蓋到最早的買進點，後面就會出現：

執行續抱 N/A
因為對腳本來說，它根本不知道你已經進場。

這就是狀態機策略最常見的坑。

5. 兩個解法
解法 A：增加計算範圍，最推薦
XQ 設定
XS指標計算範圍：日線以上 3000 筆
腳本
settotalbar(500);
這樣讓 XQ 有足夠歷史資料去推演狀態。

解法 B：新增「視覺續抱」訊號，不依賴 in_position
如果你希望就算沒有買進訊號，也能看到目前是否偏多，可以新增一個不依賴持倉狀態的訊號。

例如：

visual_hold = 0;

if state_strong_buy = 1 or state_hold = 1 then
    visual_hold = 1;
然後畫：

if visual_hold = 1 then
    plot14(low, "視覺續抱");
這樣即使 in_position = 0，也能看到目前狀態是偏多延續。

但注意，這不是「真持倉續抱」，而是「盤勢續抱」。

6. 我建議你改腳本這兩行
把原本：

settotalbar(120);
改成：

settotalbar(500);
然後 XQ 設定改成：

日線以上 3000 筆
7. 另外建議你加這個 Debug Plot
為了確認是不是 in_position 沒有被建立，可以在主圖或副圖暫時加：

plot14(in_position, "持倉狀態");
plot15(total_score, "總分");
如果你看到：

in_position = 0
但圖上已經長期偏多，那就代表：

系統沒有在歷史計算範圍內抓到買進點。

如果看到：

in_position = 1
但還是沒有續抱，那才是 signal_hold_exec 條件太嚴。

8. 最小修正版
你目前先做這三件事就好：

settotalbar(500);
XQ 設定：

XS指標計算範圍：日線以上 3000 筆
再加 Debug：

plot14(in_position, "持倉狀態");
9. 判斷結果的方法
改完後看右側最新 K 棒：

現象	代表
持倉狀態 = 1	狀態機有正常追蹤部位
持倉狀態 = 0	沒有抓到買進點，後面自然不會有執行續抱
總分有值但執行訊號 N/A	分數有算，但交易狀態沒進場
主圖狀態有強多但沒有買進	買進條件可能太嚴，尤其 structure_score = 2
10. 你這張圖的狀況，我的判斷
你現在副圖分數是有算的：

結構分 2
法人分 1
籌碼分 1
動能分 2
總分 6
代表四層分數本身沒壞。

問題比較可能在：

執行層 in_position 沒有正確進入持倉狀態
所以不是「四層指標沒算」，而是：

執行訊號需要先有買進事件，才會延伸後面的加碼、續抱、減碼、停利、賣出。

最終建議
先改這兩個：

settotalbar(500);
XQ 設定：

XS指標計算範圍：日線以上 3000 筆
再暫時加：

plot14(in_position, "持倉狀態");
如果 in_position 還是一直是 0，我們下一步就要放寬「買進條件」，特別是這段：

structure_score = 2
and total_score[1] < strong_buy_threshold
這兩個條件可能讓買進訊號太少。


// =====================================================
// 指標名稱：四層共振_主圖交易動作版
// 使用週期：日線
//
// 保留兩層訊號：
// 1. 狀態層：強多、續抱、警告、熄火
// 2. 執行層：買進、加碼、續抱、減碼、停利、賣出、停損
//
// Layer 1：價格結構
// Layer 2：法人方向
// Layer 3：籌碼強度
// Layer 4：技術動能
// Layer 5：交易執行
// =====================================================

if barfreq <> "D" then 
    raiseruntimeerror("僅適用日線");

settotalbar(500);

// ==============================
// Input
// ==============================
input:
    box_period(60, "箱型天數"),
    chip_strong_threshold(0.10, "籌碼強度門檻"),
    strong_buy_threshold(5, "強多門檻"),
    warning_threshold(2, "警告門檻"),
    add_score_threshold(6, "加碼總分門檻"),
    takeprofit_volume_rate(1.5, "停利爆量倍數"),
    takeprofit_shadow_rate(1.5, "停利上影線倍數");

// ==============================
// Variables
// ==============================
variable:
    // --------------------------
    // Layer 1：價格結構
    // --------------------------
    body_high(0),
    body_low(0),
    box_upper(0),
    box_lower(0),
    box_mid(0),
    structure_score(0),

    // --------------------------
    // Layer 2：法人方向
    // --------------------------
    foreign_buy(0),
    trust_buy(0),
    direction_score(0),

    // --------------------------
    // Layer 3：籌碼強度
    // --------------------------
    dealer_buy(0),
    top_broker_buy(0),
    key_broker_buy(0),
    gov_broker_buy(0),
    geo_broker_buy(0),
    chip_total(0),
    net_volume(0),
    chip_ratio(0),
    chip_score(0),

    // --------------------------
    // Layer 4：技術動能
    // --------------------------
    rsv_d(0),
    k(0),
    d(0),
    dif_sl(0),
    macd_d(0),
    osc_d(0),
    rsi_5(0),
    rsi_10(0),
    ma5(0),
    ma10(0),
    ma20(0),
    ema5(0),
    ema10(0),
    momentum_score(0),

    // --------------------------
    // Total Score
    // --------------------------
    total_score(0),

    // --------------------------
    // 狀態層訊號
    // --------------------------
    state_strong_buy(0),
    state_hold(0),
    state_warning(0),
    state_flameout(0),

    // --------------------------
    // Layer 5：交易執行
    // --------------------------
    in_position(0),
    entry_price(0),
    risk_swing_low(0),

    candle_body_top(0),
    candle_body_bottom(0),
    candle_body_size(0),
    upper_shadow(0),

    signal_buy(0),
    signal_add(0),
    signal_hold_exec(0),
    signal_reduce(0),
    signal_takeprofit(0),
    signal_sell(0),
    signal_stoploss(0);

// =====================================================
// Layer 1：價格結構分
// =====================================================

// 只看實體 K，不看影線
if close >= open then
begin
    body_high = close;
    body_low = open;
end
else
begin
    body_high = open;
    body_low = close;
end;

box_upper = SwingHigh(body_high, box_period, 2, 1, 1);
box_lower = SwingLow(body_low, box_period, 2, 1, 1);
box_mid = (box_upper + box_lower) / 2;

// 結構分：
// 2 = 突破箱頂
// 1 = 站上箱體中線
// 0 = 箱體中線以下
structure_score = 0;

if close > box_upper then
    structure_score = 2
else
begin
    if close >= box_mid then
        structure_score = 1;
end;

// =====================================================
// Layer 2：法人方向分
// =====================================================

foreign_buy = GetField("外資買賣超", "D");
trust_buy   = GetField("投信買賣超", "D");

// 法人分：
// 2  = 外資、投信同步買
// 1  = 外資或投信其中一方買
// 0  = 中性
// -1 = 外資、投信同步賣
direction_score = 0;

if foreign_buy > 0 and trust_buy > 0 then
    direction_score = 2
else
begin
    if foreign_buy > 0 or trust_buy > 0 then
        direction_score = 1
    else
    begin
        if foreign_buy < 0 and trust_buy < 0 then
            direction_score = -1;
    end;
end;

// =====================================================
// Layer 3：籌碼強度分
// =====================================================

dealer_buy      = GetField("自營商自行買賣買賣超", "D");
top_broker_buy  = GetField("綜合前十大券商買賣超張數", "D");
key_broker_buy  = GetField("關鍵券商買賣超張數", "D");
gov_broker_buy  = GetField("官股券商買賣超張數", "D");
geo_broker_buy  = GetField("地緣券商買賣超張數", "D");

net_volume = volume
             - GetField("現股當沖張數", "D")
             - GetField("資券互抵張數", "D");

if net_volume = 0 then
    net_volume = net_volume[1];

chip_total = foreign_buy
             + trust_buy
             + dealer_buy
             + top_broker_buy
             + key_broker_buy
             + gov_broker_buy
             + geo_broker_buy;

if net_volume <> 0 then
    chip_ratio = chip_total / net_volume;

// 籌碼分：
// 2  = 籌碼強多
// 1  = 一日多
// 0  = 中性
// -1 = 一日空
chip_score = 0;

if chip_ratio >= chip_strong_threshold then
    chip_score = 2
else
begin
    if chip_ratio > 0 then
        chip_score = 1
    else
    begin
        if chip_ratio < 0 then
            chip_score = -1;
    end;
end;

// =====================================================
// Layer 4：技術動能分
// =====================================================

Stochastic(5, 3, 3, rsv_d, k, d);
macd(weightedClose, 5, 10, 3, dif_sl, macd_d, osc_d);

rsi_5 = rsi(close, 5);
rsi_10 = rsi(close, 10);

ma5 = average(close, 5);
ma10 = average(close, 10);
ma20 = average(close, 20);

ema5 = EMA(close, 5);
ema10 = EMA(close, 10);

// 動能分：
// 2  = 三陽開泰，持續
// 1  = 四大金叉 / 二陽開泰，點火或風向
// 0  = 中性
// -1 = 熄火
momentum_score = 0;

// 熄火：跌破 5MA + KD 死叉 + RSI 死叉
if close < ma5 and k < d and rsi_5 < rsi_10 then
    momentum_score = -1
else
begin
    // 三陽開泰：多頭結構完整，動能持續
    if close >= ma5
       and close >= ma10
       and close >= ma20
       and ema5 >= ema10
       and rsi_5 > rsi_5[1]
       and k > k[1]
       and dif_sl > dif_sl[1]
       and osc_d > osc_d[1] then
    begin
        momentum_score = 2;
    end
    else
    begin
        // 四大金叉：點火
        // 二陽開泰：風向
        if (
            k > d
            and rsi_5 > rsi_10
            and dif_sl > dif_sl[1]
            and osc_d > osc_d[1]
            and close >= ema10
        )
        or
        (
            close >= ma5
            and close >= ma10
            and close < ma20
            and ema5 >= ema10
            and rsi_5 > rsi_5[1]
            and k > k[1]
            and dif_sl > dif_sl[1]
            and osc_d > osc_d[1]
        ) then
            momentum_score = 1;
    end;
end;

// =====================================================
// Total Score
// =====================================================

total_score = structure_score
              + direction_score
              + chip_score
              + momentum_score;

// =====================================================
// 狀態層：強多、續抱、警告、熄火
// =====================================================

// 熄火：風險優先
state_flameout = 0;
if momentum_score = -1 or close < box_lower then
    state_flameout = 1;

// 強多：四層共振
state_strong_buy = 0;
if structure_score >= 1
   and direction_score >= 1
   and chip_score >= 1
   and momentum_score >= 1
   and total_score >= strong_buy_threshold then
    state_strong_buy = 1;

// 續抱：結構與動能仍偏多，但未達強多
state_hold = 0;
if structure_score >= 1
   and momentum_score >= 1
   and total_score >= 3
   and total_score < strong_buy_threshold then
    state_hold = 1;

// 警告：總分轉弱，但尚未熄火
state_warning = 0;
if total_score <= warning_threshold
   and state_flameout = 0 then
    state_warning = 1;

// =====================================================
// Layer 5：交易執行訊號
// =====================================================

// K 棒實體與上影線
if close >= open then
begin
    candle_body_top = close;
    candle_body_bottom = open;
end
else
begin
    candle_body_top = open;
    candle_body_bottom = close;
end;

candle_body_size = candle_body_top - candle_body_bottom;
upper_shadow = high - candle_body_top;

// 前波低點：用近期 SwingLow 當作風控參考
risk_swing_low = SwingLow(low, 20, 2, 1, 1);

// ------------------------------
// 買進：首次進入強多，且突破箱頂
// ------------------------------
signal_buy = 0;

if in_position = 0
   and state_strong_buy = 1
   and structure_score = 2
   and total_score[1] < strong_buy_threshold then
    signal_buy = 1;

// ------------------------------
// 加碼：已持有，總分更強，動能為持續，且收過昨日高
// ------------------------------
signal_add = 0;

if in_position = 1
   and total_score >= add_score_threshold
   and momentum_score = 2
   and close > high[1] then
    signal_add = 1;

// ------------------------------
// 續抱：已持有，分數與動能仍健康
// ------------------------------
signal_hold_exec = 0;

if in_position = 1
   and total_score >= 3
   and momentum_score >= 1 then
    signal_hold_exec = 1;

// ------------------------------
// 減碼：已持有，強多退回非強多，或動能由持續轉弱
// ------------------------------
signal_reduce = 0;

if in_position = 1
   and (
        (total_score < strong_buy_threshold and total_score[1] >= strong_buy_threshold)
        or
        (momentum_score = 1 and momentum_score[1] = 2)
   ) then
    signal_reduce = 1;

// ------------------------------
// 停利：已持有，爆量長上影，且總分下降
// ------------------------------
signal_takeprofit = 0;

if in_position = 1
   and candle_body_size > 0
   and upper_shadow > candle_body_size * takeprofit_shadow_rate
   and volume > average(volume, 5) * takeprofit_volume_rate
   and total_score < total_score[1] then
    signal_takeprofit = 1;

// ------------------------------
// 賣出：已持有，熄火，或連續兩天低於警告線
// ------------------------------
signal_sell = 0;

if in_position = 1
   and (
        state_flameout = 1
        or
        (total_score <= warning_threshold and total_score[1] <= warning_threshold)
   ) then
    signal_sell = 1;

// ------------------------------
// 停損：已持有，跌破箱底或前波低點
// ------------------------------
signal_stoploss = 0;

if in_position = 1
   and (
        close < box_lower
        or close < risk_swing_low
   ) then
    signal_stoploss = 1;

// =====================================================
// 部位狀態切換
// =====================================================

// 進場
if in_position = 0 then
begin
    if signal_buy = 1 then
    begin
        in_position = 1;
        entry_price = close;
    end;
end
else
begin
    // 出場：停損或賣出後，回到空手狀態
    if signal_stoploss = 1 or signal_sell = 1 then
    begin
        in_position = 0;
        entry_price = 0;
    end;
end;

// =====================================================
// Plot 1 ~ 2：價格結構線
// =====================================================

plot1(box_upper, "箱頂");
plot2(box_lower, "箱底");

// =====================================================
// Plot 3 ~ 6：狀態層訊號
// 保留：強多、續抱、警告、熄火
// =====================================================

if state_strong_buy = 1 then
    plot3(low, "強多");

if state_hold = 1 then
    plot4(low, "狀態續抱");

if state_warning = 1 then
    plot5(high, "警告");

if state_flameout = 1 then
    plot6(high, "熄火");

// =====================================================
// Plot 7 ~ 13：交易執行層
// 保留：買進、加碼、續抱、減碼、停利、賣出、停損
//
// 注意：執行層採取優先序，一根 K 只畫一個執行訊號
// 優先序：停損 > 賣出 > 停利 > 減碼 > 加碼 > 買進 > 續抱
// =====================================================

if signal_stoploss = 1 then
begin
    plot13(high, "停損");
end
else
begin
    if signal_sell = 1 then
    begin
        plot12(high, "賣出");
    end
    else
    begin
        if signal_takeprofit = 1 then
        begin
            plot11(high, "停利");
        end
        else
        begin
            if signal_reduce = 1 then
            begin
                plot10(high, "減碼");
            end
            else
            begin
                if signal_add = 1 then
                begin
                    plot8(low, "加碼");
                end
                else
                begin
                    if signal_buy = 1 then
                    begin
                        plot7(low, "買進");
                    end
                    else
                    begin
                        if signal_hold_exec = 1 then
                            plot9(low, "執行續抱");
                    end;
                end;
            end;
        end;
    end;
end;


買進賣出 要考慮手續費 摩擦成本

完整程式碼

已思考 2 秒鐘
一句話先講白：下面這版是「四層共振 + 狀態層 + 執行層 + 摩擦成本濾網」完整主圖腳本，買進、加碼、減碼、停利都會考慮手續費、交易稅、滑價；賣出與停損則保留風控優先，不被成本擋住。

完整主圖腳本：四層共振_主圖交易動作_含摩擦成本版
// =====================================================
// 指標名稱：四層共振_主圖交易動作_含摩擦成本版
// 使用週期：日線
//
// 保留兩層訊號：
// 1. 狀態層：強多、續抱、警告、熄火
// 2. 執行層：買進、加碼、續抱、減碼、停利、賣出、停損
//
// Layer 1：價格結構
// Layer 2：法人方向
// Layer 3：籌碼強度
// Layer 4：技術動能
// Layer 5：交易執行
// Layer 6：摩擦成本濾網
// =====================================================

if barfreq <> "D" then 
    raiseruntimeerror("僅適用日線");

settotalbar(500);

// ==============================
// Input
// ==============================
input:
    box_period(60, "箱型天數"),
    chip_strong_threshold(0.10, "籌碼強度門檻"),
    strong_buy_threshold(5, "強多門檻"),
    warning_threshold(2, "警告門檻"),
    add_score_threshold(6, "加碼總分門檻"),
    takeprofit_volume_rate(1.5, "停利爆量倍數"),
    takeprofit_shadow_rate(1.5, "停利上影線倍數"),

    // 摩擦成本設定
    commission_rate(0.001425, "券商手續費率"),
    commission_discount(0.6, "手續費折扣"),
    sell_tax_rate(0.003, "賣出交易稅率"),
    slippage_rate(0.001, "滑價估計"),
    min_trade_edge_rate(0.006, "最低交易優勢"),
    takeprofit_min_profit_rate(0.015, "停利最低淨利");

// ==============================
// Variables
// ==============================
variable:
    // --------------------------
    // Layer 1：價格結構
    // --------------------------
    body_high(0),
    body_low(0),
    box_upper(0),
    box_lower(0),
    box_mid(0),
    structure_score(0),

    // --------------------------
    // Layer 2：法人方向
    // --------------------------
    foreign_buy(0),
    trust_buy(0),
    direction_score(0),

    // --------------------------
    // Layer 3：籌碼強度
    // --------------------------
    dealer_buy(0),
    top_broker_buy(0),
    key_broker_buy(0),
    gov_broker_buy(0),
    geo_broker_buy(0),
    chip_total(0),
    net_volume(0),
    chip_ratio(0),
    chip_score(0),

    // --------------------------
    // Layer 4：技術動能
    // --------------------------
    rsv_d(0),
    k(0),
    d(0),
    dif_sl(0),
    macd_d(0),
    osc_d(0),
    rsi_5(0),
    rsi_10(0),
    ma5(0),
    ma10(0),
    ma20(0),
    ema5(0),
    ema10(0),
    momentum_score(0),

    // --------------------------
    // Total Score
    // --------------------------
    total_score(0),

    // --------------------------
    // 狀態層訊號
    // --------------------------
    state_strong_buy(0),
    state_hold(0),
    state_warning(0),
    state_flameout(0),

    // --------------------------
    // Layer 5：交易執行
    // --------------------------
    in_position(0),
    entry_price(0),
    risk_swing_low(0),

    candle_body_top(0),
    candle_body_bottom(0),
    candle_body_size(0),
    upper_shadow(0),

    signal_buy(0),
    signal_add(0),
    signal_hold_exec(0),
    signal_reduce(0),
    signal_takeprofit(0),
    signal_sell(0),
    signal_stoploss(0),

    // --------------------------
    // Layer 6：交易摩擦成本
    // --------------------------
    buy_cost_rate(0),
    sell_cost_rate(0),
    round_trip_cost_rate(0),
    entry_cost_price(0),
    estimated_sell_price(0),
    net_profit_rate(0),
    volatility_rate(0),
    trade_edge_ok(0),
    profit_edge_ok(0);

// =====================================================
// Layer 1：價格結構分
// =====================================================

// 只看實體 K，不看影線
if close >= open then
begin
    body_high = close;
    body_low = open;
end
else
begin
    body_high = open;
    body_low = close;
end;

box_upper = SwingHigh(body_high, box_period, 2, 1, 1);
box_lower = SwingLow(body_low, box_period, 2, 1, 1);
box_mid = (box_upper + box_lower) / 2;

// 結構分：
// 2 = 突破箱頂
// 1 = 站上箱體中線
// 0 = 箱體中線以下
structure_score = 0;

if close > box_upper then
    structure_score = 2
else
begin
    if close >= box_mid then
        structure_score = 1;
end;

// =====================================================
// Layer 2：法人方向分
// =====================================================

foreign_buy = GetField("外資買賣超", "D");
trust_buy   = GetField("投信買賣超", "D");

// 法人分：
// 2  = 外資、投信同步買
// 1  = 外資或投信其中一方買
// 0  = 中性
// -1 = 外資、投信同步賣
direction_score = 0;

if foreign_buy > 0 and trust_buy > 0 then
    direction_score = 2
else
begin
    if foreign_buy > 0 or trust_buy > 0 then
        direction_score = 1
    else
    begin
        if foreign_buy < 0 and trust_buy < 0 then
            direction_score = -1;
    end;
end;

// =====================================================
// Layer 3：籌碼強度分
// =====================================================

dealer_buy      = GetField("自營商自行買賣買賣超", "D");
top_broker_buy  = GetField("綜合前十大券商買賣超張數", "D");
key_broker_buy  = GetField("關鍵券商買賣超張數", "D");
gov_broker_buy  = GetField("官股券商買賣超張數", "D");
geo_broker_buy  = GetField("地緣券商買賣超張數", "D");

net_volume = volume
             - GetField("現股當沖張數", "D")
             - GetField("資券互抵張數", "D");

if net_volume = 0 then
    net_volume = net_volume[1];

chip_total = foreign_buy
             + trust_buy
             + dealer_buy
             + top_broker_buy
             + key_broker_buy
             + gov_broker_buy
             + geo_broker_buy;

if net_volume <> 0 then
    chip_ratio = chip_total / net_volume;

// 籌碼分：
// 2  = 籌碼強多
// 1  = 一日多
// 0  = 中性
// -1 = 一日空
chip_score = 0;

if chip_ratio >= chip_strong_threshold then
    chip_score = 2
else
begin
    if chip_ratio > 0 then
        chip_score = 1
    else
    begin
        if chip_ratio < 0 then
            chip_score = -1;
    end;
end;

// =====================================================
// Layer 4：技術動能分
// =====================================================

Stochastic(5, 3, 3, rsv_d, k, d);
macd(weightedClose, 5, 10, 3, dif_sl, macd_d, osc_d);

rsi_5 = rsi(close, 5);
rsi_10 = rsi(close, 10);

ma5 = average(close, 5);
ma10 = average(close, 10);
ma20 = average(close, 20);

ema5 = EMA(close, 5);
ema10 = EMA(close, 10);

// 動能分：
// 2  = 三陽開泰，持續
// 1  = 四大金叉 / 二陽開泰，點火或風向
// 0  = 中性
// -1 = 熄火
momentum_score = 0;

// 熄火：跌破 5MA + KD 死叉 + RSI 死叉
if close < ma5 and k < d and rsi_5 < rsi_10 then
    momentum_score = -1
else
begin
    // 三陽開泰：多頭結構完整，動能持續
    if close >= ma5
       and close >= ma10
       and close >= ma20
       and ema5 >= ema10
       and rsi_5 > rsi_5[1]
       and k > k[1]
       and dif_sl > dif_sl[1]
       and osc_d > osc_d[1] then
    begin
        momentum_score = 2;
    end
    else
    begin
        // 四大金叉：點火
        // 二陽開泰：風向
        if (
            k > d
            and rsi_5 > rsi_10
            and dif_sl > dif_sl[1]
            and osc_d > osc_d[1]
            and close >= ema10
        )
        or
        (
            close >= ma5
            and close >= ma10
            and close < ma20
            and ema5 >= ema10
            and rsi_5 > rsi_5[1]
            and k > k[1]
            and dif_sl > dif_sl[1]
            and osc_d > osc_d[1]
        ) then
            momentum_score = 1;
    end;
end;

// =====================================================
// Total Score
// =====================================================

total_score = structure_score
              + direction_score
              + chip_score
              + momentum_score;

// =====================================================
// Layer 6：交易摩擦成本計算
// =====================================================

// 買進成本：手續費折扣 + 滑價
buy_cost_rate = commission_rate * commission_discount
                + slippage_rate;

// 賣出成本：手續費折扣 + 交易稅 + 滑價
sell_cost_rate = commission_rate * commission_discount
                 + sell_tax_rate
                 + slippage_rate;

// 來回交易成本
round_trip_cost_rate = buy_cost_rate + sell_cost_rate;

// 估計目前若賣出可拿回價格
estimated_sell_price = close * (1 - sell_cost_rate);

// 若已有進場成本，計算目前淨報酬
net_profit_rate = 0;

if entry_cost_price > 0 then
    net_profit_rate = estimated_sell_price / entry_cost_price - 1;

// 用近 14 日平均振幅估計這檔股票是否有足夠波動空間
volatility_rate = average(high - low, 14) / close;

// 交易優勢：波動空間要大於來回成本 + 最低優勢
trade_edge_ok = 0;

if volatility_rate >= round_trip_cost_rate + min_trade_edge_rate then
    trade_edge_ok = 1;

// 停利優勢：淨利要真的扣掉成本後仍足夠
profit_edge_ok = 0;

if net_profit_rate >= takeprofit_min_profit_rate then
    profit_edge_ok = 1;

// =====================================================
// 狀態層：強多、續抱、警告、熄火
// =====================================================

// 熄火：風險優先
state_flameout = 0;
if momentum_score = -1 or close < box_lower then
    state_flameout = 1;

// 強多：四層共振
state_strong_buy = 0;
if structure_score >= 1
   and direction_score >= 1
   and chip_score >= 1
   and momentum_score >= 1
   and total_score >= strong_buy_threshold then
    state_strong_buy = 1;

// 續抱：結構與動能仍偏多，但未達強多
state_hold = 0;
if structure_score >= 1
   and momentum_score >= 1
   and total_score >= 3
   and total_score < strong_buy_threshold then
    state_hold = 1;

// 警告：總分轉弱，但尚未熄火
state_warning = 0;
if total_score <= warning_threshold
   and state_flameout = 0 then
    state_warning = 1;

// =====================================================
// Layer 5：交易執行訊號
// =====================================================

// K 棒實體與上影線
if close >= open then
begin
    candle_body_top = close;
    candle_body_bottom = open;
end
else
begin
    candle_body_top = open;
    candle_body_bottom = close;
end;

candle_body_size = candle_body_top - candle_body_bottom;
upper_shadow = high - candle_body_top;

// 前波低點：用近期 SwingLow 當作風控參考
risk_swing_low = SwingLow(low, 20, 2, 1, 1);

// ------------------------------
// 買進：首次進入強多，且突破箱頂，並通過交易成本濾網
// ------------------------------
signal_buy = 0;

if in_position = 0
   and state_strong_buy = 1
   and structure_score = 2
   and total_score[1] < strong_buy_threshold
   and trade_edge_ok = 1 then
    signal_buy = 1;

// ------------------------------
// 加碼：已持有，總分更強，動能為持續，收過昨日高，且已有成本安全墊
// ------------------------------
signal_add = 0;

if in_position = 1
   and total_score >= add_score_threshold
   and momentum_score = 2
   and close > high[1]
   and net_profit_rate >= round_trip_cost_rate + min_trade_edge_rate then
    signal_add = 1;

// ------------------------------
// 續抱：已持有，分數與動能仍健康
// 續抱本身不是交易，不必用摩擦成本過濾
// ------------------------------
signal_hold_exec = 0;

if in_position = 1
   and total_score >= 3
   and momentum_score >= 1 then
    signal_hold_exec = 1;

// ------------------------------
// 減碼：已持有，有淨利基礎，且強多退回非強多，或動能由持續轉弱
// ------------------------------
signal_reduce = 0;

if in_position = 1
   and net_profit_rate > round_trip_cost_rate
   and (
        (total_score < strong_buy_threshold and total_score[1] >= strong_buy_threshold)
        or
        (momentum_score = 1 and momentum_score[1] = 2)
   ) then
    signal_reduce = 1;

// ------------------------------
// 停利：已持有，爆量長上影，總分下降，且扣成本後仍有足夠淨利
// ------------------------------
signal_takeprofit = 0;

if in_position = 1
   and candle_body_size > 0
   and upper_shadow > candle_body_size * takeprofit_shadow_rate
   and volume > average(volume, 5) * takeprofit_volume_rate
   and total_score < total_score[1]
   and profit_edge_ok = 1 then
    signal_takeprofit = 1;

// ------------------------------
// 賣出：已持有，熄火，或連續兩天低於警告線
// 注意：賣出是風控，不用成本濾網擋住
// ------------------------------
signal_sell = 0;

if in_position = 1
   and (
        state_flameout = 1
        or
        (total_score <= warning_threshold and total_score[1] <= warning_threshold)
   ) then
    signal_sell = 1;

// ------------------------------
// 停損：已持有，跌破箱底或前波低點
// 注意：停損是硬風控，不用成本濾網擋住
// ------------------------------
signal_stoploss = 0;

if in_position = 1
   and (
        close < box_lower
        or close < risk_swing_low
   ) then
    signal_stoploss = 1;

// =====================================================
// 部位狀態切換
// =====================================================

// 進場
if in_position = 0 then
begin
    if signal_buy = 1 then
    begin
        in_position = 1;
        entry_price = close;
        entry_cost_price = close * (1 + buy_cost_rate);
    end;
end
else
begin
    // 出場：停損或賣出後，回到空手狀態
    if signal_stoploss = 1 or signal_sell = 1 then
    begin
        in_position = 0;
        entry_price = 0;
        entry_cost_price = 0;
    end;
end;

// =====================================================
// Plot 1 ~ 2：價格結構線
// =====================================================

plot1(box_upper, "箱頂");
plot2(box_lower, "箱底");

// =====================================================
// Plot 3 ~ 6：狀態層訊號
// 保留：強多、續抱、警告、熄火
// =====================================================

if state_strong_buy = 1 then
    plot3(low, "強多");

if state_hold = 1 then
    plot4(low, "狀態續抱");

if state_warning = 1 then
    plot5(high, "警告");

if state_flameout = 1 then
    plot6(high, "熄火");

// =====================================================
// Plot 7 ~ 13：交易執行層
// 保留：買進、加碼、續抱、減碼、停利、賣出、停損
//
// 執行層採取優先序，一根 K 只畫一個執行訊號
// 優先序：停損 > 賣出 > 停利 > 減碼 > 加碼 > 買進 > 續抱
// =====================================================

if signal_stoploss = 1 then
begin
    plot13(high, "停損");
end
else
begin
    if signal_sell = 1 then
    begin
        plot12(high, "賣出");
    end
    else
    begin
        if signal_takeprofit = 1 then
        begin
            plot11(high, "停利");
        end
        else
        begin
            if signal_reduce = 1 then
            begin
                plot10(high, "減碼");
            end
            else
            begin
                if signal_add = 1 then
                begin
                    plot8(low, "加碼");
                end
                else
                begin
                    if signal_buy = 1 then
                    begin
                        plot7(low, "買進");
                    end
                    else
                    begin
                        if signal_hold_exec = 1 then
                            plot9(low, "執行續抱");
                    end;
                end;
            end;
        end;
    end;
end;

// =====================================================
// Debug Plot：若要檢查成本與部位狀態，可暫時打開
// 若圖面太亂，請在繪圖樣式中隱藏 plot14 ~ plot17
// =====================================================

plot14(in_position, "持倉狀態");
plot15(net_profit_rate * 100, "淨利%");
plot16(round_trip_cost_rate * 100, "來回成本%");
plot17(volatility_rate * 100, "波動空間%");
繪圖樣式建議
主要顯示
Plot	名稱	建議樣式	顏色
1	箱頂	虛線	紅色
2	箱底	虛線	綠色
3	強多	▲	紅色
4	狀態續抱	小圓點	青色
5	警告	空心圓	橘色
6	熄火	▼	灰色
7	買進	▲	綠色
8	加碼	▲	藍色
9	執行續抱	小點	淺藍
10	減碼	▼	黃色
11	停利	空心圓	紫色
12	賣出	▼	紅色
13	停損	X 或 ▼	黑色
Debug 建議隱藏
Plot	名稱	建議
14	持倉狀態	除錯時才打開
15	淨利%	除錯時才打開
16	來回成本%	除錯時才打開
17	波動空間%	除錯時才打開
重要提醒
這版最容易卡住的是 買進 條件偏嚴：

structure_score = 2
and total_score[1] < strong_buy_threshold
and trade_edge_ok = 1
如果你發現「強多很多，但買進很少」，可以先把買進放寬成：

if in_position = 0
   and state_strong_buy = 1
   and total_score[1] < strong_buy_threshold
   and trade_edge_ok = 1 then
    signal_buy = 1;
也就是先拿掉：

structure_score = 2
這樣會比較容易出現買進訊號。


b46bb12e-53e9-4967-b2cf-3d69c05f3d99.png

已思考 12s
一句話先講白：錯誤主因不是策略邏輯，而是 XQ 把 buy_、sell_、trade_ 開頭的變數誤判成保留字，所以要把所有交易成本相關變數改名。

你截圖裡主要錯誤是這幾個：

錯誤類型	原因	修正
"Buy" 不允許當成變數開頭	buy_cost_rate 開頭是 buy	改成 cost_buy_rate
"Sell" 不允許當成變數開頭	sell_tax_rate、sell_cost_rate 開頭是 sell	改成 tax_stock_rate、cost_sell_rate
"Trade" 不允許當成變數開頭	trade_edge_ok 開頭是 trade	改成 edge_ok
變數未宣告	前面保留字錯誤導致宣告失敗	改名後會消失
If 後面需要布林值	某些條件可能被前面錯誤連帶影響	改名後大多會解掉
下面給你一份修正版完整主圖腳本，已經把 buy / sell / trade 開頭全部避開。

XQ 完整修正版：四層共振主圖交易動作版
// =====================================================
// 指標名稱：四層共振_主圖交易動作_含摩擦成本版
// 使用週期：日線
//
// 狀態層：強多、續抱、警告、熄火
// 執行層：買進、加碼、續抱、減碼、停利、賣出、停損
//
// 已修正：
// 1. 避免 Buy / Sell / Trade 作為變數開頭
// 2. 成本變數改為 cost_buy_rate / cost_sell_rate / edge_ok
// =====================================================

if barfreq <> "D" then 
    raiseruntimeerror("僅適用日線");

settotalbar(500);

// ==============================
// Input
// ==============================
input:
    box_period(60, "箱型天數"),
    chip_strong_threshold(0.10, "籌碼強度門檻"),
    strong_buy_threshold(5, "強多門檻"),
    warning_threshold(2, "警告門檻"),
    add_score_threshold(6, "加碼總分門檻"),
    takeprofit_volume_rate(1.5, "停利爆量倍數"),
    takeprofit_shadow_rate(1.5, "停利上影線倍數"),

    // 摩擦成本設定
    fee_rate(0.001425, "券商手續費率"),
    fee_discount(0.6, "手續費折扣"),
    tax_stock_rate(0.003, "證交稅率"),
    slip_rate(0.001, "滑價估計"),
    min_edge_rate(0.006, "最低交易優勢"),
    tp_min_net_rate(0.015, "停利最低淨利");

// ==============================
// Variables
// ==============================
variable:
    // Layer 1：價格結構
    body_high(0),
    body_low(0),
    box_upper(0),
    box_lower(0),
    box_mid(0),
    structure_score(0),

    // Layer 2：法人方向
    foreign_buy(0),
    trust_buy(0),
    direction_score(0),

    // Layer 3：籌碼強度
    dealer_buy(0),
    top_broker_buy(0),
    key_broker_buy(0),
    gov_broker_buy(0),
    geo_broker_buy(0),
    chip_total(0),
    net_volume(0),
    chip_ratio(0),
    chip_score(0),

    // Layer 4：技術動能
    rsv_d(0),
    k(0),
    d(0),
    dif_sl(0),
    macd_d(0),
    osc_d(0),
    rsi_5(0),
    rsi_10(0),
    ma5(0),
    ma10(0),
    ma20(0),
    ema5(0),
    ema10(0),
    momentum_score(0),

    // Total Score
    total_score(0),

    // 狀態層訊號
    state_strong_buy(0),
    state_hold(0),
    state_warning(0),
    state_flameout(0),

    // Layer 5：交易執行
    in_position(0),
    entry_price(0),
    risk_swing_low(0),

    candle_body_top(0),
    candle_body_bottom(0),
    candle_body_size(0),
    upper_shadow(0),

    signal_buy(0),
    signal_add(0),
    signal_hold_exec(0),
    signal_reduce(0),
    signal_takeprofit(0),
    signal_exit(0),
    signal_stoploss(0),

    // Layer 6：交易摩擦成本
    cost_buy_rate(0),
    cost_sell_rate(0),
    cost_round_rate(0),
    entry_cost_price(0),
    estimated_exit_price(0),
    net_profit_rate(0),
    volatility_rate(0),
    edge_ok(0),
    profit_ok(0);

// =====================================================
// Layer 1：價格結構分
// =====================================================

if close >= open then
begin
    body_high = close;
    body_low = open;
end
else
begin
    body_high = open;
    body_low = close;
end;

box_upper = SwingHigh(body_high, box_period, 2, 1, 1);
box_lower = SwingLow(body_low, box_period, 2, 1, 1);
box_mid = (box_upper + box_lower) / 2;

structure_score = 0;

if close > box_upper then
    structure_score = 2
else
begin
    if close >= box_mid then
        structure_score = 1;
end;

// =====================================================
// Layer 2：法人方向分
// =====================================================

foreign_buy = GetField("外資買賣超", "D");
trust_buy   = GetField("投信買賣超", "D");

direction_score = 0;

if foreign_buy > 0 and trust_buy > 0 then
    direction_score = 2
else
begin
    if foreign_buy > 0 or trust_buy > 0 then
        direction_score = 1
    else
    begin
        if foreign_buy < 0 and trust_buy < 0 then
            direction_score = -1;
    end;
end;

// =====================================================
// Layer 3：籌碼強度分
// =====================================================

dealer_buy      = GetField("自營商自行買賣買賣超", "D");
top_broker_buy  = GetField("綜合前十大券商買賣超張數", "D");
key_broker_buy  = GetField("關鍵券商買賣超張數", "D");
gov_broker_buy  = GetField("官股券商買賣超張數", "D");
geo_broker_buy  = GetField("地緣券商買賣超張數", "D");

net_volume = volume
             - GetField("現股當沖張數", "D")
             - GetField("資券互抵張數", "D");

if net_volume = 0 then
    net_volume = net_volume[1];

chip_total = foreign_buy
             + trust_buy
             + dealer_buy
             + top_broker_buy
             + key_broker_buy
             + gov_broker_buy
             + geo_broker_buy;

if net_volume <> 0 then
    chip_ratio = chip_total / net_volume;

chip_score = 0;

if chip_ratio >= chip_strong_threshold then
    chip_score = 2
else
begin
    if chip_ratio > 0 then
        chip_score = 1
    else
    begin
        if chip_ratio < 0 then
            chip_score = -1;
    end;
end;

// =====================================================
// Layer 4：技術動能分
// =====================================================

Stochastic(5, 3, 3, rsv_d, k, d);
macd(weightedClose, 5, 10, 3, dif_sl, macd_d, osc_d);

rsi_5 = rsi(close, 5);
rsi_10 = rsi(close, 10);

ma5 = average(close, 5);
ma10 = average(close, 10);
ma20 = average(close, 20);

ema5 = EMA(close, 5);
ema10 = EMA(close, 10);

momentum_score = 0;

// 熄火：跌破 5MA + KD 死叉 + RSI 死叉
if close < ma5 and k < d and rsi_5 < rsi_10 then
    momentum_score = -1
else
begin
    // 三陽開泰：多頭結構完整，動能持續
    if close >= ma5
       and close >= ma10
       and close >= ma20
       and ema5 >= ema10
       and rsi_5 > rsi_5[1]
       and k > k[1]
       and dif_sl > dif_sl[1]
       and osc_d > osc_d[1] then
    begin
        momentum_score = 2;
    end
    else
    begin
        // 四大金叉 / 二陽開泰
        if (
            k > d
            and rsi_5 > rsi_10
            and dif_sl > dif_sl[1]
            and osc_d > osc_d[1]
            and close >= ema10
        )
        or
        (
            close >= ma5
            and close >= ma10
            and close < ma20
            and ema5 >= ema10
            and rsi_5 > rsi_5[1]
            and k > k[1]
            and dif_sl > dif_sl[1]
            and osc_d > osc_d[1]
        ) then
            momentum_score = 1;
    end;
end;

// =====================================================
// Total Score
// =====================================================

total_score = structure_score
              + direction_score
              + chip_score
              + momentum_score;

// =====================================================
// Layer 6：交易摩擦成本計算
// =====================================================

// 買進成本：手續費折扣 + 滑價
cost_buy_rate = fee_rate * fee_discount
                + slip_rate;

// 賣出成本：手續費折扣 + 證交稅 + 滑價
cost_sell_rate = fee_rate * fee_discount
                 + tax_stock_rate
                 + slip_rate;

// 來回交易成本
cost_round_rate = cost_buy_rate + cost_sell_rate;

// 估計目前若賣出可拿回價格
estimated_exit_price = close * (1 - cost_sell_rate);

// 若已有進場成本，計算目前淨報酬
net_profit_rate = 0;

if entry_cost_price > 0 then
    net_profit_rate = estimated_exit_price / entry_cost_price - 1;

// 用近 14 日平均振幅估計這檔股票是否有足夠波動空間
volatility_rate = average(high - low, 14) / close;

// 交易優勢：波動空間要大於來回成本 + 最低優勢
edge_ok = 0;

if volatility_rate >= cost_round_rate + min_edge_rate then
    edge_ok = 1;

// 停利優勢：淨利要真的扣掉成本後仍足夠
profit_ok = 0;

if net_profit_rate >= tp_min_net_rate then
    profit_ok = 1;

// =====================================================
// 狀態層：強多、續抱、警告、熄火
// =====================================================

state_flameout = 0;

if momentum_score = -1 or close < box_lower then
    state_flameout = 1;

state_strong_buy = 0;

if structure_score >= 1
   and direction_score >= 1
   and chip_score >= 1
   and momentum_score >= 1
   and total_score >= strong_buy_threshold then
    state_strong_buy = 1;

state_hold = 0;

if structure_score >= 1
   and momentum_score >= 1
   and total_score >= 3
   and total_score < strong_buy_threshold then
    state_hold = 1;

state_warning = 0;

if total_score <= warning_threshold
   and state_flameout = 0 then
    state_warning = 1;

// =====================================================
// Layer 5：交易執行訊號
// =====================================================

if close >= open then
begin
    candle_body_top = close;
    candle_body_bottom = open;
end
else
begin
    candle_body_top = open;
    candle_body_bottom = close;
end;

candle_body_size = candle_body_top - candle_body_bottom;
upper_shadow = high - candle_body_top;

risk_swing_low = SwingLow(low, 20, 2, 1, 1);

// ------------------------------
// 買進：首次進入強多，且通過成本濾網
// 若買進訊號太少，可先拿掉 structure_score = 2
// ------------------------------
signal_buy = 0;

if in_position = 0
   and state_strong_buy = 1
   and structure_score = 2
   and total_score[1] < strong_buy_threshold
   and edge_ok = 1 then
    signal_buy = 1;

// ------------------------------
// 加碼：已持有，總分更強，動能持續，收過昨日高，且已有成本安全墊
// ------------------------------
signal_add = 0;

if in_position = 1
   and total_score >= add_score_threshold
   and momentum_score = 2
   and close > high[1]
   and net_profit_rate >= cost_round_rate + min_edge_rate then
    signal_add = 1;

// ------------------------------
// 續抱：已持有，分數與動能仍健康
// ------------------------------
signal_hold_exec = 0;

if in_position = 1
   and total_score >= 3
   and momentum_score >= 1 then
    signal_hold_exec = 1;

// ------------------------------
// 減碼：已持有，有淨利基礎，且強多退回非強多，或動能由持續轉弱
// ------------------------------
signal_reduce = 0;

if in_position = 1
   and net_profit_rate > cost_round_rate
   and (
        (total_score < strong_buy_threshold and total_score[1] >= strong_buy_threshold)
        or
        (momentum_score = 1 and momentum_score[1] = 2)
   ) then
    signal_reduce = 1;

// ------------------------------
// 停利：已持有，爆量長上影，總分下降，且扣成本後仍有足夠淨利
// ------------------------------
signal_takeprofit = 0;

if in_position = 1
   and candle_body_size > 0
   and upper_shadow > candle_body_size * takeprofit_shadow_rate
   and volume > average(volume, 5) * takeprofit_volume_rate
   and total_score < total_score[1]
   and profit_ok = 1 then
    signal_takeprofit = 1;

// ------------------------------
// 賣出：已持有，熄火，或連續兩天低於警告線
// 賣出是風控，不用成本濾網擋住
// ------------------------------
signal_exit = 0;

if in_position = 1
   and (
        state_flameout = 1
        or
        (total_score <= warning_threshold and total_score[1] <= warning_threshold)
   ) then
    signal_exit = 1;

// ------------------------------
// 停損：已持有，跌破箱底或前波低點
// 停損是硬風控，不用成本濾網擋住
// ------------------------------
signal_stoploss = 0;

if in_position = 1
   and (
        close < box_lower
        or close < risk_swing_low
   ) then
    signal_stoploss = 1;

// =====================================================
// 部位狀態切換
// =====================================================

if in_position = 0 then
begin
    if signal_buy = 1 then
    begin
        in_position = 1;
        entry_price = close;
        entry_cost_price = close * (1 + cost_buy_rate);
    end;
end
else
begin
    if signal_stoploss = 1 or signal_exit = 1 then
    begin
        in_position = 0;
        entry_price = 0;
        entry_cost_price = 0;
    end;
end;

// =====================================================
// Plot 1 ~ 2：價格結構線
// =====================================================

plot1(box_upper, "箱頂");
plot2(box_lower, "箱底");

// =====================================================
// Plot 3 ~ 6：狀態層訊號
// =====================================================

if state_strong_buy = 1 then
    plot3(low, "強多");

if state_hold = 1 then
    plot4(low, "狀態續抱");

if state_warning = 1 then
    plot5(high, "警告");

if state_flameout = 1 then
    plot6(high, "熄火");

// =====================================================
// Plot 7 ~ 13：交易執行層
// 優先序：停損 > 賣出 > 停利 > 減碼 > 加碼 > 買進 > 續抱
// =====================================================

if signal_stoploss = 1 then
begin
    plot13(high, "停損");
end
else
begin
    if signal_exit = 1 then
    begin
        plot12(high, "賣出");
    end
    else
    begin
        if signal_takeprofit = 1 then
        begin
            plot11(high, "停利");
        end
        else
        begin
            if signal_reduce = 1 then
            begin
                plot10(high, "減碼");
            end
            else
            begin
                if signal_add = 1 then
                begin
                    plot8(low, "加碼");
                end
                else
                begin
                    if signal_buy = 1 then
                    begin
                        plot7(low, "買進");
                    end
                    else
                    begin
                        if signal_hold_exec = 1 then
                            plot9(low, "執行續抱");
                    end;
                end;
            end;
        end;
    end;
end;

// =====================================================
// Debug Plot
// 若圖面太亂，請在繪圖樣式中隱藏 plot14 ~ plot17
// =====================================================

plot14(in_position, "持倉狀態");
plot15(net_profit_rate * 100, "淨利%");
plot16(cost_round_rate * 100, "來回成本%");
plot17(volatility_rate * 100, "波動空間%");
這版跟上一版的差異
原本名稱	修正版名稱	原因
sell_tax_rate	tax_stock_rate	避免 Sell 開頭
buy_cost_rate	cost_buy_rate	避免 Buy 開頭
sell_cost_rate	cost_sell_rate	避免 Sell 開頭
round_trip_cost_rate	cost_round_rate	更短、更穩
trade_edge_ok	edge_ok	避免 Trade 開頭
profit_edge_ok	profit_ok	簡化
signal_sell	signal_exit	避免 sell 命名問題
你現在可以先這樣測
1. 如果可以編譯
先把 plot14 ~ plot17 設成隱藏。

2. 如果買進訊號很少
把這段：

and structure_score = 2
先註解掉：

// and structure_score = 2
也就是讓買進從「必須突破箱頂」放寬成「強多首次成立」。

3. 如果執行續抱仍然是 N/A
看 plot14 持倉狀態：

持倉狀態	解讀
0	還沒觸發買進
1	已進場，應該開始有續抱 / 加碼 / 出場訊號
最後提醒
這版已經不是單純指標，而是一個狀態機。

所以「買進」如果沒有出現，後面的：

加碼

執行續抱

減碼

停利

賣出

停損

都不會出現。

這是正常的。
因為它不是看盤提示，它是在模擬一套交易流程。


實際操作上 訊號都是要等收盤 才會有 如果隔天再操作可能還是會沒賺到錢 因為行情上沖下洗 這是策略的正常盲點 還是說可以透過 不同時區去精細化 入場和賣出點? 深度思考

已思考 4s
一句話先講白：這是日線收盤策略的正常盲點；解法不是把日線訊號改成盤中亂追，而是把系統拆成「日線判斷方向、分鐘線執行進出場」的雙層架構。

你現在這套「四層共振戰法」本質是：

日線級別的狀態判斷系統。

它很適合回答：

這檔股票是不是轉強？

結構有沒有突破？

籌碼有沒有站隊？

動能有沒有延續？

是否進入強多、警告、熄火？

但它不擅長回答：

明天早上開盤要不要追？

開高後拉回多少可以買？

盤中急殺是洗盤還是轉弱？

要不要在 10:00 前先停利？

尾盤又拉起來要不要補回？

這些是「執行層」問題，不是「方向判斷層」問題。

一、這是不是策略正常盲點？
是。
而且是所有日線策略都會遇到的盲點。

日線策略的訊號通常要等收盤後才確認，因為你的條件大量使用：

close
average(close, 5)
average(close, 10)
average(close, 20)
rsi(close, 5)
k
d
macd
這些東西在盤中會一直變。

所以如果你盤中提早判斷，會遇到一種狀況：

10:30 看起來強多
13:00 被殺下來
收盤強多消失
這叫 訊號重繪風險，或者更白話：

盤中看起來有，收盤就沒了。

所以日線策略如果嚴謹，通常要等收盤確認。

但等收盤確認之後，隔天再買，又會遇到：

昨天收盤強多
今天開高 5%
追進去後回落
這就是你說的：

上沖下洗，訊號對，但進場點很爛。

所以這不是你策略壞掉，而是策略層級還不完整。

二、真正問題：你現在混在一起的是兩件事
要分清楚：

層級	任務	時間尺度
策略判斷層	決定方向與狀態	日線
執行交易層	決定買在哪、賣在哪	分鐘線 / 盤中
你目前的系統已經把「策略判斷層」做得不錯。

但你現在缺的是：

Intraday Execution Layer：盤中執行層
也就是：

日線給方向
分鐘線找位置
這才比較接近實戰。

三、不要用「不同時區」，要用「不同週期」
你說的「不同時區」我理解應該是：

不同時間週期。

例如：

用途	建議週期
大方向	日線
進場執行	5 分 / 15 分
停利停損	5 分 / 15 分
趨勢確認	30 分 / 60 分
噪音過濾	日線 / 60 分
所以不是看美股、歐股那種「時區」，而是做：

多週期交易系統
也就是：

日線：決定能不能做
60 分：確認趨勢是否延續
5 分 / 15 分：決定怎麼買賣
四、最合理的架構：日線訊號，不直接買；隔天盤中等執行條件
你的日線系統可以定義：

今日收盤出現強多
= 明日列入可交易名單
≠ 明日開盤直接買
這個觀念非常重要。

正確流程應該是
T 日收盤：
日線強多成立

T+1 日盤中：
等待 5 分 / 15 分執行條件

若條件成立：
進場

若開太高或盤中轉弱：
放棄
這就把策略從「訊號交易」變成「計畫交易」。

五、隔天怎麼買？三種進場模型
你可以把「買進」拆成三種型態，不要全部用同一招。

模型 1：開盤回測買進
適合：昨天強多，今天開高但沒有直接噴出。

邏輯
昨日強多
今日開盤不跌破昨日收盤太多
盤中拉回到 VWAP / EMA20 / 昨日收盤附近
5 分 K 重新站回均線
買進
白話
不追開高，等它回來給你上車。

適合情境
情境	說明
強勢股開高震盪	等回測
昨日剛突破	等不跌回突破點
不想追高	用 VWAP 或 EMA 當參考
模型 2：突破確認買進
適合：昨天強多，今天盤中整理後再突破。

邏輯
昨日強多
今日前 30 分鐘形成區間
股價突破 opening range high
成交量放大
買進
公式概念
Opening Range High = 今日前 30 分鐘最高價
買進條件：

close_5min > opening_range_high
volume_5min > average(volume_5min, 20)
白話
不是開盤追，而是等它盤中證明還有人願意往上推。

模型 3：尾盤確認買進
適合：怕盤中騙線，希望訊號穩一點。

邏輯
昨日強多
今日盤中沒有跌破關鍵支撐
14:00 後仍站在 VWAP 上
總分或動能沒有明顯轉弱
尾盤買進
白話
不吃盤中最高速，但降低被早盤洗掉的機率。

這種很適合你的系統，因為你的日線訊號本來就偏收盤確認。

六、隔天怎麼賣？也要拆成三種
你現在有：

減碼

停利

賣出

停損

但實戰上，賣出也不能全等收盤。

尤其是停損，不能等收盤確認。

1. 停損：盤中即時執行
條件
跌破昨日箱底
或跌破昨日買進 K 棒低點
或跌破昨日突破點
這種不能等收盤。

因為等收盤可能已經大跌。

白話
停損是保命，不是等確認。

2. 停利：盤中分批執行
條件
盤中爆量長上影
或漲幅達到 2R / 3R
或跌破 5 分 VWAP
這時候可以先出一部分，不一定全賣。

3. 賣出：收盤確認或次日處理
如果不是急跌，只是分數轉弱，可以等收盤。

例如：

總分從 6 掉到 4
但沒有跌破支撐
這種不必盤中慌張砍。

七、最核心的改法：把交易訊號拆成「收盤訊號」與「盤中執行訊號」
現在你腳本裡的買進邏輯是：

日線強多 + 突破箱頂 + 成本過濾 = 買進
這會讓人以為：

出現買進訊號就要買。

但其實更好的語意是：

日線買進訊號 = 明日可交易
建議改名。

主圖狀態語言建議
原本	建議語意
買進	明日觀察
強多	多方候選
加碼	明日可加碼觀察
減碼	明日風險提高
停利	盤中停利候選
賣出	收盤出場
停損	盤中硬停損
這樣更接近現實。

因為日線訊號不是交易所下單指令，而是隔天的作戰計畫。

八、建議的完整交易流程
T 日收盤
日線系統輸出：

訊號	隔天動作
強多 / 買進	加入明日觀察名單
加碼	明日找盤中加碼點
減碼	明日若反彈無力先減
停利	明日開高或上影轉弱先收利
賣出	明日開盤或反彈賣出
停損	隔日若跳空破位，嚴格處理
T+1 盤中
用 5 分 / 15 分執行：

日線背景	盤中觸發
買進候選	回測 VWAP 不破後站回
買進候選	突破前 30 分高點
加碼候選	突破昨日高且量增
減碼候選	跌破 VWAP
停利候選	爆量長上影
停損候選	跌破箱底 / 突破點 / 買進 K 低點
九、最推薦的雙週期版本
我會這樣設計：

日線：Signal Engine
負責輸出：

watch_buy
watch_add
watch_reduce
watch_takeprofit
watch_exit
watch_stoploss
意思是：

明天可買進觀察

明天可加碼觀察

明天要減碼觀察

明天要停利觀察

明天要賣出觀察

明天要停損觀察

5 分線：Execution Engine
只在日線允許時執行：

if daily_watch_buy = 1:
    等 5 分線進場條件
例如：

5 分線站回 VWAP
5 分線突破前 30 分高點
5 分線 KD 轉強
5 分線成交量放大
十、盤中執行訊號應該怎麼設？
買進執行條件
可以用三選一：

A. 回測 VWAP 買
昨日 daily_buy_candidate = 1
今日盤中 close_5min > VWAP
且 low_5min 曾回測 VWAP 附近
且 close_5min > open_5min
B. Opening Range Breakout
昨日 daily_buy_candidate = 1
今日 09:00~09:30 區間高點形成
5 分 K 收過該高點
量能大於 5 分均量
C. 拉回 EMA20 買
昨日 daily_buy_candidate = 1
今日 5 分 K 拉回 EMA20
未跌破昨日關鍵支撐
重新站上 EMA5
十一、盤中出場訊號怎麼設？
停損
跌破昨日箱底
或跌破昨日突破點
或跌破進場 K 低點
減碼
跌破 5 分 VWAP
且 5 分動能轉弱
但尚未跌破日線支撐
停利
急拉後爆量長上影
或漲幅達 2R / 3R
或跌破 5 分 EMA10
十二、為什麼不能完全靠更細週期解決？
這點要誠實講。

分鐘線可以改善進出場，但不能消除不確定性。

它會帶來新問題：

好處	代價
進場更精準	假訊號更多
停損更快	容易被洗出去
可避免追高	可能錯過噴出
可抓盤中轉弱	增加盯盤壓力
可以降低滑價	增加交易頻率
所以不是週期越小越好。

而是：

日線決定要不要做
5 分 / 15 分決定怎麼做
如果你拿 1 分線去做，可能會太吵。

我會建議：

角色	週期
主要執行	15 分
精細入場	5 分
不建議新手用	1 分
十三、最適合你的設計：日線 + 15 分 + 5 分
三層時間框架
層級	週期	功能
大方向	日線	四層共振狀態
執行判斷	15 分	是否真的轉強 / 轉弱
精準觸發	5 分	買進、加碼、停損
實戰流程
日線強多
↓
隔天不直接買
↓
15 分不跌破 VWAP / 昨收 / 箱頂
↓
5 分突破盤中高點
↓
買進
這比隔天開盤直接買合理很多。

十四、你這套策略真正的盲點
我會把盲點分成三類。

盲點 1：日線訊號滯後
這是正常的。

因為你要收盤確認，就一定慢。

解法：

不改日線訊號，而是加盤中執行層。

盲點 2：隔日跳空與開高回落
這也是正常的。

解法：

不開盤追價，用 opening range / VWAP / 回測進場。

盲點 3：盤中洗盤造成誤殺
這是多週期系統的新盲點。

解法：

停損不要設太貼，至少用昨日突破點、箱底、ATR，而不是單根 5 分低點。

十五、加入 ATR 會更穩
你現在停損用：

box_lower
risk_swing_low
可以再加 ATR 緩衝：

停損價 = box_lower - ATR(14) * 0.5
這樣比較不容易被剛好跌破箱底一點點洗掉。

十六、最終建議：把訊號重新分成兩種
第一種：日線訊號叫「計畫」
日線訊號	重新命名
買進	明日買進觀察
加碼	明日加碼觀察
減碼	明日減碼觀察
停利	明日停利觀察
賣出	明日出場觀察
停損	明日硬風控
第二種：盤中訊號叫「執行」
盤中訊號	意義
5 分站回 VWAP	可進場
突破 30 分高點	可追突破
跌破 VWAP	減碼
跌破日線箱底	停損
爆量長上影	停利
十七、如果只用 XQ 日線，怎麼降低盲點？
如果你暫時不做分鐘線，可以做三個保守修正：

1. 買進不要隔天市價追
改成：

隔天開盤價 <= 昨收 * 1.03 才允許買
避免開太高追。

2. 用限價買
例如：

買進價 = 昨收附近
或 昨日箱頂附近
或 昨日收盤價回測 1%~2%
3. 隔天若開高爆量長上影，不買
這種很容易被倒貨。

十八、實戰版 SOP
收盤後
跑日線四層共振。

找出「明日買進觀察」清單。

標記每檔：

昨日箱頂

昨日箱底

昨日高點

昨日低點

昨日收盤

ATR 停損位

隔天盤中
買進候選
只做三種情況：

回測 VWAP 不破再站回。

突破前 30 分鐘高點。

回測昨日箱頂不破。

不買情況
開盤跳空太高。

直接跌破昨日箱頂。

爆量長上影。

大盤轉弱。

持有後
跌破盤中 VWAP：減碼觀察。

跌破昨日箱底：停損。

爆量長上影且總分轉弱：停利。

日線仍強：續抱。

十九、結論
你的策略盲點不是錯，而是自然存在：

日線訊號穩，但慢。
分鐘線訊號快，但吵。
所以要做的是：

日線定方向，分鐘線定價格。

不要把日線訊號當成隔天無腦買賣指令。

它應該是：

明日作戰計畫
真正的買賣點，交給 5 分 / 15 分執行層處理。

五歲小孩都懂的版本
日線就像天氣預報。

它告訴你：

明天可能適合出去玩。

但它不會告訴你：

你幾點出門不會淋雨。

所以你還要看即時雷達圖。

在交易裡：

東西	像什麼
日線	天氣預報
15 分線	天空變化
5 分線	你出門那一刻有沒有下雨
所以日線說可以買，不代表開盤就衝。

要等盤中也配合。

三個口訣記憶
1. 日線給方向，分鐘線給位置
日線負責選股與判斷，分鐘線負責進出場。

2. 收盤訊號是計畫，不是下單
看到強多，隔天列入觀察，不等於開盤市價追。

3. 停損可以盤中，買進要等確認
風險要快，進場要等。





解釋
