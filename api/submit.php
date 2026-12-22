<?php
// Hostinger version of /api/submit (same contract as api/submit.js on Vercel).
// Put your token in ../../private/config.php (outside public_html):  <?php return ['MONDAY_TOKEN' => '...'];
header('Content-Type: application/json; charset=utf-8');
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { http_response_code(405); echo '{"ok":false}'; exit; }
$cfgFile = __DIR__ . '/../../private/config.php';
$cfg = file_exists($cfgFile) ? include $cfgFile : [];
$TOKEN = $cfg['MONDAY_TOKEN'] ?? getenv('MONDAY_TOKEN');
$BOARD = 5108026540; $APIV = '2026-10';
// Board groups follow the lead's status: new leads land in the "new" group, the lead type goes into the source column.
$NEW_GROUP = 'group_mm9ef3ce'; $NEW_STATUS = 'جديد';
$SOURCES = ['org'=>'الموقع — جهات','ind'=>'الموقع — أفراد','ws'=>'الموقع — ورش'];
$AUDL = ['org'=>'جهة','ind'=>'فرد','ws'=>'استضافة ورشة'];
$NOTIFY = $cfg['NOTIFY_USERS'] ?? [79792126,115275119,120406950,122266775];
$TYPES = [
 'org'=>['التقييم السلوكي للقيادات'=>'التقييم السلوكي للقيادات','تقييم فرق العمل'=>'تقييم فرق العمل','شراكة استشارية'=>'شراكة استشارية','استفسار آخر'=>'استفسار جهة'],
 'ind'=>['اللقاء التعريفي المجاني (30 دقيقة)'=>'لقاء تعريفي مجاني (فرد)','التقييم السلوكي + جلسة قراءة النتائج'=>'تقييم + جلسة قراءة (فرد)','استفسار آخر'=>'استفسار فرد'],
 'ws'=>['تطوير القيادات'=>'ورشة: تطوير القيادات','تطوير قادة الفرق التطوعية'=>'ورشة: قادة الفرق التطوعية','التوجيه المهني لطلاب الثانوي'=>'ورشة: التوجيه المهني'],
];
function c($v,$n=300){ return mb_substr(trim(preg_replace('/[\x00-\x1F\x7F]/u',' ',(string)$v)),0,$n); }

// simple rate limit: 5 / 10 min / IP
$rl = sys_get_temp_dir().'/bh_rl_'.md5($_SERVER['REMOTE_ADDR'] ?? 'x');
$h = array_filter(json_decode(@file_get_contents($rl) ?: '[]', true) ?: [], fn($t)=>time()-$t<600);
if (count($h) >= 10) { http_response_code(429); echo '{"ok":false,"error":"rate"}'; exit; }
$h[] = time(); @file_put_contents($rl, json_encode(array_values($h)));

$b = json_decode(file_get_contents('php://input'), true) ?: [];
if (!empty($b['website']) || (int)($b['elapsed'] ?? 0) < 3000) { echo '{"ok":true}'; exit; }
$aud = in_array($b['audience'] ?? '', ['org','ind','ws'], true) ? $b['audience'] : null;
$name=c($b['name']??'',120); $org=c($b['org']??'',160); $email=c($b['email']??'',160); $msg=c($b['message']??'',3000);
$phone = c($b['phone']??'',30);
$phone = strtr($phone, ['٠'=>'0','١'=>'1','٢'=>'2','٣'=>'3','٤'=>'4','٥'=>'5','٦'=>'6','٧'=>'7','٨'=>'8','٩'=>'9','۰'=>'0','۱'=>'1','۲'=>'2','۳'=>'3','۴'=>'4','۵'=>'5','۶'=>'6','۷'=>'7','۸'=>'8','۹'=>'9']);
$phone = preg_replace('/^00/','+',preg_replace('/[\s\-().]/','',$phone));
$err=[];
if(!$aud)$err['audience']=1; if(!$name)$err['name']=1;
if(!filter_var($email,FILTER_VALIDATE_EMAIL))$err['email']=1;
if($aud!=='ind' && !$org)$err['org']=1;
if($aud==='ind'){ if(preg_match('/^(\+?966|0)?5\d{8}$/',$phone)) $phone='+966'.substr($phone,-9); elseif(!preg_match('/^\+?\d{8,15}$/',$phone)) $err['phone']=1; }
if(!$msg)$err['message']=1;
$typeLabel = $aud ? ($TYPES[$aud][c($b['type']??'')] ?? null) : null; if(!$typeLabel)$err['type']=1;
if($err){ http_response_code(422); echo json_encode(['ok'=>false,'errors'=>$err]); exit; }
if(!$TOKEN){ http_response_code(503); echo '{"ok":false,"error":"not_configured"}'; exit; }

$lt=$b['last_touch']??[]; $ft=$b['first_touch']??[];
$utm = !empty($lt['utm_source']) ? implode(' / ', array_filter([c($lt['utm_source'],80),c($lt['utm_medium']??'',80),c($lt['utm_campaign']??'',80)])) : 'مباشر';
$fmt=function($t){ $o=[]; foreach(['utm_source','utm_medium','utm_campaign','utm_term','utm_content','gclid','fbclid','referrer','landing'] as $k) if(!empty($t[$k])) $o[]="$k: ".c($t[$k],200); return $o?implode(' | ',$o):'—'; };
$dt = new DateTime('now', new DateTimeZone('Asia/Riyadh'));
$notes = implode("\n", [$msg,'',"نوع الزائر: {$AUDL[$aud]}","الطلب: ".c($b['type']),"آخر مصدر: ".$fmt($lt),"أول مصدر: ".$fmt($ft),"الصفحة: ".c($b['page']??'',300),"التاريخ: ".$dt->format('Y-m-d H:i')." (الرياض)"]);
$cols = ['text_mm961w74'=>$name,'email_mm96wbf5'=>['email'=>$email,'text'=>$email],'dropdown_mm96cgte'=>['labels'=>[$SOURCES[$aud]]],'color_mm9644nh'=>['label'=>$NEW_STATUS],'color_mm9rajhq'=>['label'=>$typeLabel],'text_mm9rn6wr'=>$utm,'long_text_mm96yvmy'=>['text'=>$notes]];
if($phone) $cols['text_mm969rgh']=$phone;

function monday($q,$v,$TOKEN,$APIV){
  $ch=curl_init('https://api.monday.com/v2');
  curl_setopt_array($ch,[CURLOPT_POST=>1,CURLOPT_RETURNTRANSFER=>1,CURLOPT_TIMEOUT=>15,CURLOPT_HTTPHEADER=>['Content-Type: application/json',"Authorization: $TOKEN","API-Version: $APIV"],CURLOPT_POSTFIELDS=>json_encode(['query'=>$q,'variables'=>$v],JSON_UNESCAPED_UNICODE)]);
  $r=curl_exec($ch); $code=curl_getinfo($ch,CURLINFO_HTTP_CODE); curl_close($ch);
  $j=json_decode($r,true); if($code>=300||!empty($j['errors'])||!empty($j['error_message'])) throw new Exception($r ?: "http $code");
  return $j['data'];
}
try{
  $d = monday('mutation($b:ID!,$g:String!,$n:String!,$c:JSON!){create_item(board_id:$b,group_id:$g,item_name:$n,column_values:$c,create_labels_if_missing:true){id}}',
    ['b'=>$BOARD,'g'=>$NEW_GROUP,'n'=>$aud==='ind'?$name:$org,'c'=>json_encode($cols,JSON_UNESCAPED_UNICODE)],$TOKEN,$APIV);
  $id=$d['create_item']['id'];
  $text="طلب جديد من الموقع — {$AUDL[$aud]}: $typeLabel — $name".($org?" / $org":'')." — المصدر: $utm";
  foreach($NOTIFY as $u){ try{ monday('mutation($u:ID!,$t:ID!,$x:String!){create_notification(user_id:$u,target_id:$t,text:$x,target_type:Project){text}}',['u'=>$u,'t'=>$id,'x'=>$text],$TOKEN,$APIV);}catch(Exception $e){} }
  echo '{"ok":true}';
}catch(Exception $e){
  $log = __DIR__.'/../../private/failed-submissions.jsonl';
  @file_put_contents($log, json_encode(['t'=>date('c'),'aud'=>$aud,'name'=>$name,'org'=>$org,'email'=>$email,'phone'=>$phone,'type'=>$typeLabel,'msg'=>$msg,'utm'=>$utm,'err'=>$e->getMessage()],JSON_UNESCAPED_UNICODE)."\n", FILE_APPEND);
  @mail('info@bawsalat-alinsansa.com','=?UTF-8?B?'.base64_encode('طلب من الموقع (لم يصل لـ Monday)').'?=', $notes."\n\n$name | $org | $email | $phone | $typeLabel", "Content-Type: text/plain; charset=UTF-8");
  echo '{"ok":true}';
}
