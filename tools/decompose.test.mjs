import { test } from "node:test";
import { decompose } from "./decompose.mjs";
function runSyntheticTests() {
  const close = (a,b) => { if (Math.abs(a-b)>1e-10) throw new Error(`Expected ${b}, got ${a}`); };
  const rows=(p1,m1,p2,m2)=>["young","old"].flatMap((group,g)=>Array.from({length:4},(_,i)=>({mouseId:group+i,group,totalCells:100,macrophageCells:g?p2:p1,meanExpression:g?m2:m1})));
  let a=decompose(rows(20,2,40,2)); close(a.total,.4);close(a.abundance,.4);close(a.expression,0);close(a.covariance,0);close(a.residual,0);
  a=decompose(rows(20,2,20,4));close(a.total,.4);close(a.expression,.4);close(a.abundance,0);
  a=decompose(rows(20,2,40,4));close(a.total,1.2);close(a.abundance,.6);close(a.expression,.6);close(a.residual,0);
  const cov=rows(20,2,20,2);cov[4].macrophageCells=40;cov[4].meanExpression=4; a=decompose(cov);close(a.covariance,.075);close(a.residual,0);
  for (const bad of [[],rows(19,2,40,2),rows(20,2,40,2).map(r=>({...r,mouseId:"duplicate"})),rows(20,2,40,2).map(r=>({...r,meanExpression:NaN})),rows(20,2,40,2).slice(1)]) {
    let threw=false;try{decompose(bad)}catch{threw=true}if(!threw)throw new Error("Invalid input accepted");
  }
  return "9 synthetic cases passed (4 valid scenarios, 5 rejected inputs)";
}
test("decomposition identities and invalid inputs", () => { runSyntheticTests(); });
