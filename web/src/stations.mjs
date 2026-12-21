export const stations=[
 ['Identity','Separate equal values from source identity.'],['Transformation','Test which maps really carry an inverse.'],
 ['Invariance','See what remains and what does not prove sameness.'],['Correspondence','Compare a witness, a failed check and an exhausted budget.'],
 ['Reconstruction','Distinguish a point, a whole fiber and no preimage.'],['Composition','Check the intermediate domain before comparing paths.'],
 ['Recursion','Inspect which pocket changes affect verified scope.'],['Observation','Change what an observer can distinguish.'],
 ['Verification','Read independent replay and retain refutations or unknowns.']];
export const allowedFixture=(text,allowed)=>typeof text==='string'&&text.length<=262144&&allowed.includes(text.trim());
export function stationExamples(deck,i){
 if(!Number.isInteger(i)||i<0||i>=stations.length||deck.classification!=='REPLAYED_EXACT_FIXTURES')throw Error('unsupported fixture');
 return deck.families.slice(i*3,i*3+3);
}
