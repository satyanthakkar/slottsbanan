import * as THREE from 'three';export{THREE};export const clamp=(x,a,b)=>Math.min(b,Math.max(a,x)),lerp=(a,b,t)=>a+(b-a)*t,trees=[];
export let L='fairway',SL=0;export const setL=(l,s=0)=>{L=l;SL=s};
export const height=(x,z)=>-z*SL,normal=(x,z,n)=>n.set(0,1,SL).normalize(),lie=()=>L,sdf={wat:()=>-50,forest:()=>-50},inMap=()=>true,waterLevel=()=>-99;
