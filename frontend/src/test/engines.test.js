import { describe, it, expect } from 'vitest';
import {runABTest} from '../pages/ABTestPage';
import {matchKeyword} from '../pages/KeywordPage';
const kwMatch=(...args)=>matchKeyword(...args).matched;
function abTest(...args){
 const r=runABTest(...args);
 return {...r,pValue:Number(r.pValue),lift:Number(r.lift),winner:!r.significant?'No winner':r.winner==='Control A'?'A':'B'};
}
// Tests
describe('ABTestEngine', () => {
  it('detects significant difference', () => {
    const r = abTest(10000, 500, 10000, 650);
    expect(r.significant).toBe(true);
    expect(r.pValue).toBeLessThan(0.05);
    expect(r.winner).toBe('B');
  });
  it('reports no winner for small difference', () => {
    const r = abTest(1000, 100, 1000, 102);
    expect(r.significant).toBe(false);
    expect(r.winner).toBe('No winner');
  });
  it('positive lift when B converts better', () => {
    const r = abTest(5000, 200, 5000, 300);
    expect(r.lift).toBeGreaterThan(0);
  });
  it('A wins when A converts better', () => {
    const r = abTest(8000, 640, 8000, 480);
    expect(r.winner).toBe('A');
  });
});

describe('KeywordMatchEngine', () => {
  it('exact match passes', ()     => expect(kwMatch('buy running shoes','buy running shoes','EXACT')).toBe(true));
  it('exact match fails extra',   () => expect(kwMatch('running shoes','buy running shoes','EXACT')).toBe(false));
  it('phrase match in longer query', () => expect(kwMatch('running shoes','best buy running shoes online','PHRASE')).toBe(true));
  it('broad match with stemming', () => expect(kwMatch('run shoes','I need shoes for running','BROAD')).toBe(true));
  it('broad match fails no overlap', () => expect(kwMatch('cheap pizza','buy running shoes','BROAD')).toBe(false));
});
it('matches independent scipy two-sided reference for default inputs',()=>{
 expect(abTest(10000,500,10000,650).pValue).toBeCloseTo(5.1816511e-6,8);
});
it('rejects invalid conversion counts',()=>{
 expect(()=>runABTest(100,101,100,50)).toThrow();
});
