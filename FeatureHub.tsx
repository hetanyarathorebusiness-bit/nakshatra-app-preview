import React, { useState } from 'react';
import { Text, TextInput, TouchableOpacity, View } from 'react-native';

type Props = { featureName: string; chartData: any; submitted: any; apiBaseUrl: string; onBack: () => void };
type Person = { name: string; date: string; time: string; place: string };

export default function FeatureHub({ featureName, chartData, submitted, apiBaseUrl, onBack }: Props) {
  const [place, setPlace] = useState('Ajmer, Rajasthan, India');
  const [panchangDate, setPanchangDate] = useState(() => { const d=new Date(); return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); });
  const [personARole, setPersonARole] = useState<'groom'|'bride'>('groom');
  const [second, setSecond] = useState<Person>({name:'',date:'',time:'',place:''});
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const isPanchang = featureName.toLowerCase().includes('panchang');
  const isMatch = featureName.toLowerCase().includes('matching');
  const call = async (path: string, body: any) => {
    const response = await fetch(apiBaseUrl.replace(/\/$/, '') + path, {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || 'Calculation failed.');
    return data;
  };
  const birthPayload = (p: Person) => {
    const m = p.time.match(/^(\d{1,2}):(\d{2})\s?(AM|PM)$/i);
    if (!/^\d{2}\/\d{2}\/\d{4}$/.test(p.date) || !m) throw new Error('Use DD/MM/YYYY and a time such as 10:21 AM.');
    let h = Number(m[1]) % 12; if (m[3].toUpperCase() === 'PM') h += 12;
    const [d,mo,y] = p.date.split('/');
    return {name:p.name,birth_date:y+'-'+mo+'-'+d,birth_time:String(h).padStart(2,'0')+':'+m[2]+':00',place:p.place};
  };
  const calculate = async () => {
    if (!apiBaseUrl) { setError('Backend connection is not configured.'); return; }
    setBusy(true); setError(''); setResult(null);
    try {
      let data: any;
      if (isPanchang) data = await call('/api/panchang/from-place',{day:panchangDate,place});
      else if (!chartData?.chart || !chartData?.signature) throw new Error('Calculate your birth chart first in the Kundli section.');
      else if (isMatch) {
        const other = await call('/api/chart/from-place',birthPayload(second));
        data = await call('/api/compatibility',{chart_a:chartData.chart,signature_a:chartData.signature,chart_b:other.chart,signature_b:other.signature,person_a_role:personARole});
      } else {
        const path = featureName.toLowerCase().includes('horoscope') ? '/api/horoscope' : '/api/remedies';
        data = await call(path,{chart:chartData.chart,chart_signature:chartData.signature});
      }
      setResult(data);
    } catch (e:any) { setError(e?.message || 'Could not calculate this feature.'); }
    finally { setBusy(false); }
  };
  const field = (key: keyof Person, label: string, hint: string) => <View key={key} style={{borderBottomWidth:1,borderColor:'#EBD8C5',paddingVertical:9}}>
    <Text style={{fontSize:12,fontWeight:'700',color:'#57182B'}}>{label}</Text>
    <TextInput value={second[key]} onChangeText={v=>setSecond(p=>({...p,[key]:v}))} placeholder={hint} style={{fontSize:14,color:'#57182B',paddingVertical:7}} />
  </View>;
  const line = (label:string,value:any) => <View style={{paddingVertical:9,borderBottomWidth:1,borderColor:'#EBD8C5'}}><Text style={{fontSize:10,color:'#806D68'}}>{label}</Text><Text style={{fontSize:14,fontWeight:'700',color:'#57182B',marginTop:3}}>{String(value ?? '—')}</Text></View>;
  const timeAt = (value:string) => value ? new Intl.DateTimeFormat('en-IN',{timeZone:result?.timezone || 'Asia/Kolkata',hour:'numeric',minute:'2-digit'}).format(new Date(value)) : '—';
  return <View style={{backgroundColor:'#FFFCF7',borderRadius:20,padding:20,borderWidth:1,borderColor:'#EBD8C5'}}>
    <Text style={{fontSize:10,letterSpacing:2,fontWeight:'800',color:'#A64B25'}}>NAKSHATRA • VEDIC TOOLS</Text>
    <Text style={{fontSize:24,fontWeight:'800',color:'#57182B',marginTop:10}}>{featureName}</Text>
    <Text style={{fontSize:12,color:'#806D68',lineHeight:18,marginVertical:10}}>Calculations and traditional interpretations are shown separately. Results are not guaranteed predictions.</Text>
    {isPanchang ? <>
      <Text style={{fontWeight:'700',color:'#57182B'}}>City / place</Text>
      <TextInput value={place} onChangeText={setPlace} placeholder="City, State, Country" style={{fontSize:14,color:'#57182B',paddingVertical:10}}/>
      <Text style={{fontWeight:'700',color:'#57182B',marginTop:8}}>Date (YYYY-MM-DD)</Text>
      <TextInput value={panchangDate} onChangeText={setPanchangDate} placeholder="2026-12-22" style={{fontSize:14,color:'#57182B',paddingVertical:10}}/>
      <Text style={{fontSize:10,color:'#806D68'}}>Uses the selected city's timezone and Hindu sunrise convention.</Text>
    </> : isMatch ? <>
      <Text style={{fontSize:12,color:'#806D68'}}>Person 1: {submitted?.name || 'Your saved chart'}. Choose the traditional role used for directional Varna/Gana scoring, then enter person 2.</Text>
      <View style={{flexDirection:'row',gap:8,marginTop:10}}>
        {(['groom','bride'] as const).map(role=><TouchableOpacity key={role} onPress={()=>setPersonARole(role)} style={{padding:10,borderRadius:9,borderWidth:1,borderColor:personARole===role?'#A64B25':'#EBD8C5',backgroundColor:personARole===role?'#F8E7D2':'transparent'}}><Text style={{color:'#57182B',fontWeight:'700'}}>Person 1 as {role}</Text></TouchableOpacity>)}
      </View>
      {field('name','Second person’s name','Full name')}
      {field('date','Date of birth','DD/MM/YYYY')}
      {field('time','Time of birth','10:21 AM')}
      {field('place','Place of birth','City, State, Country')}
    </> : <Text style={{fontSize:12,color:'#806D68'}}>{chartData?.chart ? 'Your calculated birth chart is ready.' : 'Calculate your birth chart first in the Kundli section.'}</Text>}
    {error ? <Text style={{color:'#B23A32',fontSize:12,marginTop:10}}>{error}</Text> : null}
    <TouchableOpacity onPress={calculate} disabled={busy} style={{backgroundColor:'#E5A13A',padding:14,borderRadius:11,alignSelf:'flex-start',marginTop:16}}>
      <Text style={{fontWeight:'800',color:'#57182B'}}>{busy ? 'Calculating…' : isMatch ? 'Calculate compatibility →' : 'Calculate now →'}</Text>
    </TouchableOpacity>
    {result ? <View style={{marginTop:18}}>
      {result.limbs ? <>
        <Text style={{fontSize:20,fontWeight:'800',color:'#57182B'}}>Panchang • {result.date}</Text>
        {line('PLACE',result.place)}{line('WEEKDAY',result.weekday)}{line('SUNRISE',timeAt(result.sunrise))}{line('SUNSET',timeAt(result.sunset))}{line('MOONRISE',result.moonrise?timeAt(result.moonrise):'Not occurring in this local date')}{line('MOONSET',result.moonset?timeAt(result.moonset):'Not occurring in this local date')}
        {Object.entries(result.limbs).filter(([k])=>!k.includes('longitude')&&!k.includes('index')).map(([k,v])=>line(k.toUpperCase(),v))}
        {Object.entries(result.ends_at||{}).map(([k,v])=>line(k.toUpperCase()+' ENDS',v?timeAt(String(v)):'After this Panchang day'))}
        {Object.entries(result.daily_timings||{}).filter(([_,v])=>!!v).map(([k,v]:[string,any])=>line(k.replaceAll('_',' ').toUpperCase(),timeAt(v.start)+' – '+timeAt(v.end)))}
        <Text style={{fontSize:10,color:'#806D68',marginTop:10}}>{result.calculation_note}</Text>
      </> : null}
      {result.themes ? <>
        <Text style={{fontSize:20,fontWeight:'800',color:'#57182B'}}>Your chart themes</Text>
        {line('CURRENT MAHADASHA',result.running_dasha?.mahadasha)}
        {line('CURRENT ANTARDASHA',result.running_dasha?.antardasha)}
        {line('LAGNA',result.lagna)}{line('MOON SIGN',result.moon_sign)}{line('JANMA NAKSHATRA',result.moon_nakshatra)}
        {result.themes.map((p:any)=>line(p.planet,p.sign+' • House '+p.house+' • '+p.nakshatra))}
        <Text style={{fontWeight:'800',color:'#57182B',marginTop:12}}>Current sidereal transits</Text>
        {Object.entries(result.current_transits||{}).map(([name,v]:[string,any])=>line(name,v.sign+' • '+v.house_from_lagna+'H from Lagna'+(v.retrograde?' • Retrograde':'')))}
        <Text style={{fontSize:10,color:'#806D68',marginTop:10}}>{result.interpretation}</Text>
      </> : null}
      {result.items ? <>
        <Text style={{fontSize:20,fontWeight:'800',color:'#57182B'}}>Traditional practices</Text>
        {result.items.map((p:any)=>line(p.planet+' • '+p.traditional_association,p.practice))}
        <Text style={{fontSize:10,color:'#806D68',marginTop:10}}>{result.safety}</Text>
      </> : null}
      {result.factors ? <>
        <Text style={{fontSize:20,fontWeight:'800',color:'#57182B'}}>Ashtakoota • 36 Guna Milan</Text>
        {line('TOTAL SCORE',result.score+' / '+result.maximum)}
        {line('SCORING ORIENTATION',result.orientation?.person_a_role+' / '+result.orientation?.person_b_role)}
        {line('PERSON 1 MOON',result.person_a?.moon_sign+' • '+result.person_a?.nakshatra)}
        {line('PERSON 2 MOON',result.person_b?.moon_sign+' • '+result.person_b?.nakshatra)}
        {result.factors.map((p:any)=>line(p.name,p.score+'/'+p.maximum+' • '+p.details))}
        {line('BHAKOOT DOSHA INDICATOR',result.dosha_indicators?.bhakoot?'Flagged':'Not flagged')}
        {line('NADI DOSHA INDICATOR',result.dosha_indicators?.nadi?'Flagged':'Not flagged')}
        {line('PERSON 1 MANGLIK SCREEN',JSON.stringify(result.dosha_indicators?.manglik_person_a))}
        {line('PERSON 2 MANGLIK SCREEN',JSON.stringify(result.dosha_indicators?.manglik_person_b))}
        {result.traditional_exceptions?.map((v:string,i:number)=> <Text key={'e'+i} style={{fontSize:10,color:'#806D68',marginTop:8}}>• {v}</Text>)}
        {result.limitations.map((v:string,i:number)=> <Text key={i} style={{fontSize:10,color:'#806D68',marginTop:8}}>• {v}</Text>)}
      </> : null}
    </View> : null}
    <TouchableOpacity onPress={onBack} style={{borderWidth:1,borderColor:'#E5A13A',borderRadius:10,padding:12,alignSelf:'flex-start',marginTop:18}}><Text style={{fontWeight:'700',color:'#57182B'}}>← Back to home</Text></TouchableOpacity>
  </View>;
}
