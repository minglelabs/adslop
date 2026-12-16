const test=require('node:test'),assert=require('node:assert');
const{byKeyword,findLink,readLink,match}=require('../match.js');
test('descriptions map to games',()=>{
  for(const[t,k]of[['핀 뽑았는데 용암이 쏟아지는 광고','pin'],['숫자 문 지나면 사람이 늘어나는 광고','run'],['x2 문 통과하는 군대','run'],['탑 올라가면서 숫자 낮은 애부터 잡는 거','tower'],['스핀 돌리는 룰렛 spinning','none'],['주차장에서 차 빼는 게임','carjam'],['물 색깔 맞춰 병에 붓는 퍼즐','none'],['대문 열고 청소하기','none']])
    assert.equal(byKeyword(t)||'none',k,t)});
test('link is found inside text',()=>assert.equal(findLink('이거 https://youtu.be/abc?x=1 봤어'),'https://youtu.be/abc?x=1'));
test('only ad platforms are fetched',async()=>{
  for(const u of['http://localhost:4173/','http://169.254.169.254/x','https://instagram.com.evil.test/','https://evilinstagram.com/'])assert.equal((await readLink(u)).unsupported,true,u);
  assert.equal((await readLink('https://instagram.com:8443/')).ok,false)});
test('text works without an AI key',async()=>{const k=process.env.ANTHROPIC_API_KEY;delete process.env.ANTHROPIC_API_KEY;const r=await match({text:'핀 뽑는 광고',images:[]});assert.equal(r.game,'pin');assert.equal(r.via,'keyword');if(k)process.env.ANTHROPIC_API_KEY=k});
