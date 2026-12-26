"""Render assets/activity.svg from real GitHub data. Standard library only.

    GITHUB_TOKEN=... python scripts/activity.py      # official GraphQL API (CI)
    python scripts/activity.py                       # no token: public profile calendar

Every number on the card comes from GitHub. Nothing is estimated or padded.
"""
from __future__ import annotations

import datetime as dt
import base64
import json
import zlib
import os
import re
import sys
import urllib.request
from pathlib import Path

USER = os.environ.get("PROFILE_USER", "asadullah-dev1")
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "activity.svg"
_GLYPHS_Z85 = (
    "c-ri}3733JcGdS)(k;wjt8mN_SJ=#$KPVeWFa<mdGqnH#8bAmmg#6iketSn&-ps1kdcDK~ElF$j>-"
    ")czcZeIqi8Ji8&+q)`C%^KWzwz(>*>C^o7k=kQzx5lx{Hs6ug`86Q`5*nOfA`zJ@vncAzh3yipZw?-"
    "e)OZC|It7D$$yFqR{Gta|Iz<+|MQP??Uz#1C6|7gt$!=CU(3+nzWXtMOz*iT{`{W4yFa8Q9`Z{+dORf`m)7DbDf=lkUrTQM?Yke>y!2yDNk6ul"
    "t}R#ncz<HAC7$?mj|aAKiN_uBU$5V0dM~SfD`j5Gj5m$?E%)QSAN5<!<64Iw+;cp5j0=As@%PaW{e7k5I``k#8t>dc%esy^FFbc1^PSg>dR+Sv"
    "FaFlrxVClZ<+Y`2;ji%}`-UD3>2s+etsEa;ar6;i@h3jMqSkqN%jH&vj+c_gCAV8{?Na06(I0EvdcWjaFY&*8%xjKsDLt-PE6!_-"
    "Lmd0Ml{I6G;<BdWtwuj^-csTATZ^H}EzY@qq+9Fxl4)WbODZ}qCC(Y|Hf}9OjB&0j&gZz6XizQj-"
    "W~(hqb;e&v&Su()8fDQU$6b9f91<jE~Dq0=1iRC)h@Ffx6;aG_IY8z<9OrQoHzbn+pQfj9ywonOolOzTVL^<GUJi;(#N{C=-"
    "!@lv^B<R#J9u@>PLxh<+`Hh#!-F2d5LQV-"
    "5YHm(GR7>eXHF{=6Ug599#Bz_B?OLh;~Ms=7^!p@p1jyO3c(8?a7Qwd}&`X9P38A${K24iFR>hV)k)d;xW-"
    "7(Y<<7rbCCuc#rvaKQ1wXZ!yO2E2dzb>z$L2sWRG(sq#NRCVadzX7QfMM{d^|4~schqEqUaw^B047}ODsjDf1<(h5s%#7DH-igu@U;V=qku>$n"
    "th}po!Ge(q~XU%#TBg4ZrQZf59a-7HSjo+C8(No;tX4UgJ@^~H7((k;S>uC)4(>R_-V|U~I6*0WGni|KLYSH>5-"
    "C}XYgQC~kap^I%HM${&?4sk?=P|wbJ-T1lYbwNlBc>G3i>}m*;&>}DeRW>_J3>fPh3n$}d~`ie$9TSuE$esQ&-Jv2`)MD~qrJQR-~D(VO-"
    "p*#rQsfN9!q*e`{FSpR^;lpey~X6i#V>T^HQgNF01J38k3cqYxl!qhFo}f9B+$780TyMe(-x-"
    "e~hO4kC>!9k0a05u^jq6UeD#xnB}JNFj~4>?oT-4B{614yaP#;Q(R^Nvj#FMX3&i3GRj5Acn8N4Q-"
    "a@1X}Z3Iz~TPVhaOjkzafsd8UNOKPx?Kkm9C$RM%+Io4?{r2k>~3e@8fsg&-"
    "Jv2`)MD~JN)=#eJrD#CR@>;e2Cn*T_SgXbw0MptrEGJ54^1^k;~!eoFNf1!ydhtna72dKACp6JQ)-"
    "|KK>rkD0ZQcjPY>|sWD@n#<4RsnIa5aNUnHE4Qa<zk`#-"
    "n72BSsnvSucb&QG8GHZ3k^)Y{t!b8VcL&fLJviQBk?>%}z$1!{!lC{P=dPuLzmKtAMk@76H_^lzyI{R?D&S-"
    "D?)@STyOutyw$jch?jmh6~d^z$kuF5gQZH3h6MRHTee&~E4a^ku%SX?2k62p(ws9KDYBJ8^%Ribw+|3gmCT5dhAohf8|9l9SGKT4LY=Zkb?e_;"
    "O3xIVtT)g}oWJ${oC5qk!`Uq?vD5Wp3o5pAq-Ux|IGg!CyPpINZ6k7_Sv4@LHCFFodM@2N38**l{rqYs!F^jsWo^q9_L<TKA_A+dKv`<a^T7df"
    "_V+LmJ<YfVdpSrE@}p&CRxrDK$9XWx#!vd12lW9Iajm$CSIp(|p%*r9I?Q5k3KL$PaSZzP_{A5(qh8Z-"
    "S*{UDv|eox5ZxaUuQ+*2B>LPOgxZ>SKwD0cZngG|50QXGdSEx+~3wa8f125(Mv^q73{H&ls^+-52@)CE?y9>Gzn4EjTiz`^U-"
    "z`EXl(j?gi|I9}NTiNZ4?&pTw*ko?>E|25L<JH?zrj}mM<unIHBU+f*FJmy&>R1wdMU_x&Z0veO)g&nTojK5}J4CA5rxyM%k1ovKouqsrs}2^)"
    "xWuS+&6^&&Q4DA3MzL1j)nT>2$G@-"
    "4llU$4oP%paZ(ZDaZ6V6zQCBv(c=WZz?%n!h<oiIz{jZNE#M}<Ge64Tmc#mZt+WCC%Db&_fbl&6d{LJ}D<(MlT^Yf<(#AF!#{Vg`S9Bq4Bh~U`"
    "Q&=_J%d5d<%dI_l!v)^XGO79~^ckyG<9;BPKwKP_bANiPo3yt{g<DIO~wBDohzlH32kAFX!S6f{AXCKXrC2}`Djwj=T&-"
    "mXSy&*x5)`~R33MkjSw02(Yi}ctgygh`d$a|Y;%z_*eF|-48?-"
    "^^Bohyb&GMzI_g7~e^F5P#;%?y9Yz#9`?vafB~*L;qa#P4yBt{*I_8480Q7y9ge`q(ey_l)d|>qC9+5_Ni-WP+O=mI&&7VbfsOj+tFp!SPy}v{"
    "2O8phA&5yaG7#8jejm4d2yteTeqBA3clbg=o(Hj5vl!uR1TW7Wo}jo9j!=eC}rl=Xo4?KF5N#!!F;fn&-"
    "v+MP>|J1nu4J{}`Vsi!wh3KZIjUwcNgy?ln}N3{c6!auypgRSH`hf-"
    "^SX5Q;V4Tcst32p@Yh43XYKgR1J=A@e6>vCk3PjJFin;_p6m4DpbCo)7)bH*tLo6`T7t76LmMy%v%W`y@n=?4!&@hwPuSwQL?LtvmKv?T@8c>q"
    "Z4kG%Owyoh3VI+e^LqoC(nj1Dy8$7<)Df@_~)lQ5U6A)MT43R&K1cdFs2caHH?)WBnXkW2#$Y(ykXGl~KCT^w@dPFJptn{5Zl!ZOAw23z>bE%_"
    "7uPX;EeA`!qS3lp1WSl<eKPW4@pkM|-6Lq5&08R*o_6YwU{QEQssblbi0x9;-EJ;_&=9-pbtPA$e-pw9;p!%wxZW6qx7=p`po6?6DtfD)l-"
    ";9QP}ihJ=hG7F6uQC{VFMHRejZPTiZ6x<8b%P*0|mF^=)6I?otFXsWqsZAmMLJqn}Ml4W=AL(F9)QF}<Dp}9L!O!4<}q$?w6Z^q<2yb?t}bB<4"
    "jJq^Vp_8fkW`}H*~F+=O)J%ji3(=hiv%(hcCcu5iuRX8-"
    "Y_=2U!#uYIMu6$czbCozmYmYlRHc{Kd+&#>4AH5DUhTy<85d9iM68)$n+78E+^m|NGUC(;cFvl=zm`B$0>34Jtoku@wm=oR-"
    "dxy#qZX9WDR~ZW$-s7Fo4l#H|M;|LZTHF$ztsIYOOm0MEuTodgH1Q;~(5IPgag^@PIoE{yBV_-yh>Wh$UJxr6Zv;m^iK9dT%{oto=BZHkROl~L"
    "fgNu=rb5~)v2+g+K8)ypL_&NU;}w!>>hBecvUA2Nz@e0)8FWzWI|Vg4%s^?Bc=$rHT<cbjy1ZzE-"
    ">!(Y*4e$7_VF!vj6$+tTQuw*nd>nm*;@+T9!K|&yh{ZizztD~14R83X0?_|NHH%JpNFO#zgN^sd4gn?#0W-juf4nZ`@d61cxKf-"
    "v(^s~AZZJbrr%>`cxK@=lS9XD4g?0zw*V<yfK2^fim&IH+|TCD^K@*<=lquZey*oI5`64-"
    "Qu5bjxBoHFiGiLU1I^}kK|nB1%iL0_F>SSjorLw^&h?lg_A=e@Pgq!^yM(aLs43{L`1&w87`W)%&Ka(#HS~!Yd5XQm2<9A`(xDlh896+jjCfd|"
    "GGf`buvl(#|0Mkw3ha$3HQC8y1<uf|V+m}>-"
    "`I}7d2;;4xWr1I@~|x3j|Rc>IP!RDAnVZYyu8Ku(U^wSKFd``V738SW3%fB{7{Q9u5bqG7|YJaR<$A?9nqzwT%;7mQ`4Si?!)iYnHkF)WrXc6_"
    "Oi@AEI%Kw#FvVtUi7IP5r{gna^m-"
    "b*u+1GFvGEx{Je_04p|!WyJ#9_+#vcLLB{n35k66({5%~orjp;s?=ofBU|Q4tw2$Yhy>7ohBpke9@>e;0rR{{CE@N36D&j4s0%MSI?8cFP<~W*"
    "u$8pN_F;{hexcl@x9JD+?jv*G3&Jj8ME^k|0FRc*AD<V?L!P4_}l;ic#`|VBZ7FpO4bZU1;#qnecpxzyi^)gv6EG&Ap%PSj;`S3PU=tX2ylbVX"
    "^7ao8clfK9Yi9>2yHAN1|=vz0Gj8IU*-a%Mmf=Rf?gu%NW+TBFt;zUFMkC2GS-"
    "C3ICv!;96dfZBTx+ndPbQ_q36{~be`gQC>j<M%*q#L@7W2QgWEJ7Y*Jf<-wCJs{U@e$H`$P+B7b$71HGq~gy(I_Lia3-}WDcDeb&{a~`dB>4-"
    "prm?~`;w_?pK7&^&-"
    "110&aL}4x#lJ1xE`s;{jzvbEe}7RBkz+WZkD1=`oA1yma??h?SGMqzwo^VpZ*X^!h3H+e~N#<Sb=};>E?$q8*@;`YzR7x*%ERCW0nOK#%w$Mmg"
    "A5ydmJ`qV|8&e(E=N@`;q8er-mFa4JkC_fB$F*^FJ&Ax+gAd5hxl6tQt2J`DdbALa#gY_i)3!nCJh;$vkiP`rcz-"
    "{TA28J^4HRv5ohzPW87oUT**MPq(-"
    "D&d>~5k<plV@ii;NQQ}MLRdXO36AgWN%3pYBjYVOT_i&GB+RL`9QUtV`E6+v^r{h@7h`fxGbIMnbQc<N`q0WbbfLo1YYd)7ML)fOs9KykgK0cV"
    "&gob2;EzirbZLr#8gAq;Zns)@J+7(ka);+R`U>LJ`-"
    "1n+Oa{(tMt^acIR)Sbz!ePAOGa_;zqbn=s#j)@6&fZn*B$buGX292T|5ysj;Yf`jovaGXcJ{N%W`k14X3R0Bg#xXp)}H#I6`Wl*ImdAP#fP06X"
    "6jo(rHrS&NnJ_AA&x9r`z9aRP~0iDbY^|@B>|%lO7>~8jf4o2!Z`I)h*GX(q`0-0YPpSQP4qkpS{!jFFMMh^CwxBo(C^W&x_&O-"
    "zt}wEd2349xE;x_<H*}NV#ll{XXuijBs^##$op+hLccTAuyh-XsMzR5F&4&N=J^HVIK~;30V6yjw8U-"
    "0>CK$(@+RXpiCKQZU`J7kZw?WRz>P=V2=m4FHC+C3W_C6Q0%n-$dy|mFs5&p$Ld;df|6$j#9PDvDj{BxqAmP{0!WsSAWjBTkJX(tMI4pC+{Z8-"
    "2X7(N-+i$VnVlf}LIBJX6HbZoT9wIt|$sICwvh{P$=f>Kb%Pwe+A=PwV2*c7wq9<+Wol`-&h&WB$1RaGF7lJe{wj2Hy$Gt}sZLa)Im*7??Qt-"
    "1RC}ugUs5VPj!lydM4B(jM>mdXgGL&U$ky^HhWk_Pjd0WShm9lVF(?4!q`mB6oLs8Qh?YM`v$TLR05;$Of-"
    "%uPi_3w+}yB}k*(@X7euXPl+P^2{ej0CYQ%(!Xq7{{WKK~-oPsX|0ITg_-PDGw=nGI{V6p$}<I6t7)W4ms_z)_0L2ncPF8>wR3Gt3Bgcieq+Q-"
    "R*tg1_~~jzjTt_m!#;n;1VOy3&@9Wy+=F&-"
    "LRLyLWCbCCYB<^%;Nbi47o7!Izgjvp@BbqYw~^m<&USwKy1JCBG$fmiv;r|1|A|{pbj1cRAbQ*Q^zUDF;u`&YzcPkhY%}W#^xcB7;&F>EdT`&i"
    "o|Ag!EK<hv?X_ZjfE)xI3`6`pjPKuN=7VzEcFL@nJ-&1#t?ps$s9s!Y-^U_LeWCQe%S$Aoy)S7<yv*UoC(p^I7XjkKQO#J-"
    "{dgUSZ|ML$f<^x6H|7|>E?4hhCOM=;d)k3l~=Iqfghs!z=Qc$PA*A%nCo`k$~K&GUho;Qt}rl@Tq>8j4GT7ETl4s8dGWZ&!-"
    "$M_xG>|1jC}|rA-tyAeWz^YV>=VIpG9Xl#E&S%1{)Rkcyv0B=#ZbYpu-cG!v+g43Q{Zjq%S}dHs#rs<)qGjt~|m-"
    "gQP7YhKIaC9qGvgN!ZBPZ8k7vSaPJD#jX;0kB+4K1H|KCn>^U^BI$j3yIL~Ju%fgZ;L$@4*rTlW18d-"
    "W;*`&8MPHk{KAukBgYZ}ilcn%izgP<CP(ap80rfo|$?k_oSG^cAn3=HvM%W3&kv&1vmuVi?OL4%M)zgxkAm>?3baCxj%!h!TI2?ZHQkfCWwqbO"
    "{*MxGxfCw^i==zRWmeG~<JY*vA-#9)^%IK{4-oN(wd&2~I-"
    "xt4!e3y$jd~rIbq5OXGLM$Hhe}3_pIUbKG@t86KspZF<ZzqKI*H25M?WNK7(&%0q!%L%iX%sJw`bS`Cti3emUK(pJjkT9X^U|2zOM|J;OkvZ-r"
    "j%Q%Y0E6As~nH8I70a!a+1a_60t}Wjyc;qPSlB2i~@mP7=fLM51;QCC=oY4zh*_Nr8%v=oZ53pS{B^5&-"
    "23bAp(&(>wJvyo^%#g`OEC^_VhQte#qmpqDk~OPuMy%=9a#NJ2DHdku+Zdyl?~fmJb8qBIvS%u%T<WWS`>LKDy8<aTyS(#xNq*E#-"
    "5aTyRzKl3)C~eR!vMOYFB-U<&%!(D49_#I|_FTNR5opoW4K9uaj=&xW6`2z7K;_VtC=uV17^S;u)*2|@PbFD@sftau;8&J=LFR$~xC!+eiD?K-"
    "6<8!#D@PLM~rXyb3REv`Ae>`>I=Z+(7Q4)1ygLzvgK>yzBw@xhFE=b;Lb_@V9m1+($czx|L4^{`y%_J0>df5-*w$sxps<U-"
    "RzXa0t7O>!YW$pt2LtdVd`fGZ?OftiA10;J7>*Qi)7^tMeu$83A?xonB}eMlEN1WDrliO(jUx00W~s$a*Ew{xU1{7&0gV`^%VnKN+v47Z4vIVi"
    "9{`a6BSR{4?k28fXqN-18+(d>W?C3Q3;;-P3V-ot@;!Im{GRX8?GXJQ?*=z0JOa=5lb&jWeM^G8a0pQKpbA>S?4kk0(By=WDIxwyZeP-Cib&n%"
    "W|m?>weh6GaBxaoS@%l)*U=kYx}pYN-C!{6Wk5H4~>{GBiM>W=0nXs<%(Gh>x6*-nC#0^KASA$teWJ9Uos&F>)WIv)Sx`*8-"
    "M**ToZc9gd4v9g$WrT1;TbWNcwHu&b~D-f0LP&!aSh18Qn@j^0zQ3<t{>(Ou(Qat8k-"
    "|nCH?NB@7+i!ooGX8jFoL0t<QF7i;5b&WN0imh=3S>C`_OfjL?pMnuYnneVo4J=w-"
    "pi)%Wz+Yv>3i9vy==N;q@V@^t&VXXTgM8|rrqgRoCIGkAY(4HfbceH0oA>L#$G^aFQBv+P}&P<>;+W4fYPxSP~Quvd|p6<&GGO3F%tiek@zo=`"
    "~T|%95co!A_CS@qlG#RDSOtlI$Fx#e*$c1D$Q-Z5LfC7pvEs?9txsK3aA|&TPrK?LPl~6p{r`89sd#fXh4sp)FU7iLmrNS+jry)8h!_Q&-"
    "HC9{e3^Ldt2D*c7zxZc*D&Y09$Dl0!(OOTHH27dVkPEEh}jC?~i^O%Ed9tG+-lF@C<>D4wX8h7}bA|*>`23p0qoujQ`-&-"
    "RH*yjEKNppo#)i7`ImIsIkF>W}5Z)u&=MH+X)udV7{(`v>D{)Aej@$rhxCP^IKzQ<F)_r#h2CvPkVd>nz_;&zJVZVN8Orxw1mE&^@_(7jlD{=5"
    "wOt$jjM4vowat}_m3W**@<F>ZgKs1*%Hz-RF-fv#2jahYLMb(%=0pyK$<-"
    "6yQk&{vMuZeVy#Th`&=Eul!A4VZP1@=1Bt)?`vvN`_C|0d0b~NQ`2I%7A<my6uhKq#>6c#7lEC}~u?+0PmHGAs#PT0M0%3<=$t$AE^vZA$+7>&"
    "$dgK4|fQe2A*T=F8Gy|k2q8XUhFf{P0gt#JDqTp!!?InWsPtJ(bH{h!=St9PmKTku)ME|Fcp(7C5oJz3@fGlPg2_<K1kciAbI|az>%gAG6cEIx"
    "8CL;ZUauqVOUVt-HZ|T)xQ^m+{Y~!OUmLHPzM*4$r?1bE7zAI?jR)mNG6U;5y!B|63I#1f*tR=@gICC9wwE<BPmS~VRQS4Mf2V<i~#>DogElg;"
    "ujn34Ax^hp#pnE4tfPWL=P#OU$XgLgVTPQ}=BAjzHY$5?`14)Ffi72B$bT<}&Vi>}egtT08XbDFdRyn9NguO#CM9Heo4JwLF70Z-"
    "Z27r0If=I+{#7ML<MmLnD_gHBJo{5nkM6lu~LY(r!5>pTDGhQ|9%qTC;jPUNn$o}(_oX^&|)7H7;c}toyutpT7@W7+7CQYt@srHa2sfRz!0AvB"
    "n&{bm7BN7tk`%TFj-"
    "O`=!M5=dTjH`g`U8xsE8yz|l(@_Qj5eg(aUjp`CINC!{0s<K5)xd;z>VTUbkO2Z9=qPM1=qTAhrC4tlVd1nv#8$AZiRy^8z$8G61;^Esu9qu=z"
    "Y+36cuEHXV^#$d=DbXY#ELRCx?sQpS|vYEd*vM_Tnr=T{al}=wLAHT=jHwUIGz?aWArah**?{K@&0h~+i(bC&X8)fQDoBJn4=T)#04vADq+o$P"
    "hx2pFhF&P?lL~5dLFLkdC2^Xm^O+tDt<2l)kXg+K6X(|?*QVD!qQ~yp`|w^4TUQY3x^LX?l59?>M&Ln9ma2T7{2AbjOj3rbeN8G7}@|GhR2Hz!"
    "+Q?$jBnV_*MN_mp@32dCIpjd+E^_}Q&xKKO1a74I+TreYYI{my~piGgPe&{UvP`az@MBzY2_J|Cfv$R$%l<J7iOwPp?MUlN1-"
    "YOCS$oy&3aJZ$|k8^{Rl&i!pvJ5C@ydV(a^IYn+<%}P?S?EFjA#rIX2>|DaHc@`M4PZA!)MIH^zb8;f4aRR=ws!lV_DwcQT5SR>|-"
    "n=*TJ=9;7Bs-"
    "3E${oE;d}Br{mmgMREmAA8W7R+R@m{eVGld(g)obXy*~{V%KJmrvuf_W0~o0xD|A2|)N_DWa_L=})U<XneFvhF6L30a;LSjSpaSjn9_WteR>aH"
    "Q>sY*kB}xlsEYsg<#TZL49YRS%=OE2on4)itS?>6~}37j(ncTYl$dDn4O_Ab=`xRC3HV36wrGhzB06j<`e-"
    "(OfcFAnwz9B&ROA@7?>igP8sEc&hCPeJvzT>Bj$HDT7%p{MPVg^Y8nRN;fxoqBl(;S7zw~Y5?7>S1AYt0E413MRi<)<l(pw6#VpBWer=0lkJrn"
    "3`<ExI6G|btpmGS46n}W{n5xCje@r71?AU{qpoiYZUOhJUrEZ+2lU0P`350=6+1Z=+@7ckXH~o#EuT8(W28Rm@N;f93W}holLTE426q7SXdQ<z"
    "@o7LPWa7(BK@mc@sS(pp|I27Sen)m^3apvKh)SRqLqlD`8CNEZWRfNS!Q+i`xiBmEF$Rh*W1)4wuTRCcwbRKHQ+XVIykJH3mV8Cun(zl_xS^$Z"
    ")E5J5}7dVeLH+&N}K3?C9eWz?{W(xSEqL?lLbB13EAMPFwhnE%c22`e`E9KL|rUzJ(k7p&QZ!rjPPY|B0{78ZO0umv>Nx+Bc;@~!TM<0ld?ydP"
    "Y!6@uZL*U5DTNsqZy?gI(Gc;uIq6ikS584qAp+XP}@{R&*q+fWc`p4Z>*)Nz6xH?d>@J~5CPwq+yz`V8qOj`g7Q{kL;=87<<TL6NQkXP2qtrXw"
    "ngcF5P0nQ3%k@P&Z*X=)9`q%*f`eBMdWAUM$RZKW^n_>uAb_NMOtejeUyjifxSKF<+b|DO^00LdR0LV@J!BtVd*a6sh;tf?`<8G)qxhe=$B|J="
    "nHrZS2?wZuyHA3X??#)ReRxozqlAUNJsJb+%<0+p9+v!)HKUPS^gd2nNaID$~5r2t)KVoW1Ec`bgw*~^o@UpiujInuZUW&IjJkLzfx1oQ`cYr)"
    "^(NAw!SnMneSkY-"
    "H8*kBOZlUA2;nAcwA)LuJB=VSKohirk4J9ml$+HLS7VI|tfDie%Uk`X8M%M_5MqCc363Zo$K?K(>;|juqfopQTMJ}a06IlEagpI`?09@47r&wK"
    "AUgN*}`i1GGUBCKyY+_Y~M66dj0LY9mwAg8~i<b1c=ZR?hsA&hr>$4H_RViR1D~VNjLpKElg&jd?eC+$ivOYVT?GGXKVnVO#3B9@}^je<K96h0"
    "D^@N_)6L6xmOy}=2L2)0;z?)v%SSU<r64#^;2o;(HERrAt1kdDXex8m@=<q}MP4(DIXZcNamc4ZHUOH(novl`FHA_;3rBl{kI^*|PI!9sY{Mz>"
    "n&mT%T@$0AUcBhiG?YTe+i<t;;tJrqh{)+shwF`D3t#AYQxY4##-"
    "?r0mr(jp`8EAIWd~9opIi~>RbI#bv*0?y@X}Z0YIFpNR$6J}^Hb(B*8*(33nO4$*kF~S&m$mjbw$@&^)?T;PUahq^Yu$4ADT8uZYyU9S#@@907"
    "pB_JqP4%8YJHn(<5_F(XnDVJo{S+XPxJ8)id*5QdPL-xidNI~Kdk<TfB%TfVoEYdKhW0vA7~;^o5;*2OyoU2e<&^A|L}eLZTRGuvN8q3WO0xn>"
    "iu>IR9B@tm+&md^(Bt{HqG>)z#KX760v5(303_hV$F8&o2ST$!}b7mHR?)oyn)F_CV_#!W+j(}^B4P&|CWQ@ML7(h&WTS}2Zz(vb-"
    "^OnE=RSFL{~WyJTCIR-sA~dSrY`czsQd53bn=9U){w+HY1Xo)q-"
    "_!c+mW*uo?*hAVwMN74g9|&oPlFVXt%x{JNdEB=#~#8xcoL0lDr`xUx)b_+hli$%#wThE4N6Y^uYs!+CZ}1&cz2B!^PfbWReJ7<sgshZ9l60x`"
    "8V49#W*2hRr502?j|?4i^Q+zjEGaI79PVxMcBf#bu&Kmhe35Vvt-5_%rf$F`b#jQM|jcD9V0Rb`Dx1nqJ*Pm7MhHit1Bi%=>t+z)~kqLPuYf-b"
    "Slr4h))_dzs$q-"
    "R4q&cnkmOPR?9bcI;63?gv?WyPY&B2&hvoDa=T3eK5SrQ6{z79frR`E;&wk+=V?X;Qs8)%oq5^2AQ{Tc?nh_l3Oug;|mB8!D~bOUF?534sEF7="
    "5qENNEa<mBExvmy|-Sj+3_DHaXAm)`3whQB}65Q($oX5x!oz!E=-"
    "K9O6jBe`DjgHK|;Y50xTB5KSc65ub3^MA4qMqXPbx7p>_(o#H(^im7jiIH9_@R)*v%WP+@V2;TH_Sh6ch`2Rj!II$WZj~PQj##qM6SPwC9t%rX"
    "L#p$XrZu|{UCf5k09KRhAb43l0=))pOmeo>(#y|+Xg7^OO$$vyhG*#y|?=}REuS%RixxxGA<5M)lg4Zaz8Z|vyi}=fk$G}Of&ma2RCnCpfKte1"
    "aw*y=;N?F0K%Zi1)ff{^UiV|TK;+-"
    "KLmXwjFn3~i2_Br#6EcL`BJ*4PIn#om^KSfFHWQ=?aQuK!?8X(HaSMzY;F=3G6O(f1%xs!nID*3O=sCX0I5VRQJHpGZi1ike?PKk_s^M84b*@m"
    "@QlvaNgH5kj*?y!(EvAF~?GP)l+4bqz`Fq$Xt*ug`8=OyzSr$;e|l7by?S*$g-"
    "!gb8`9U>V1E!HG*gxOw<oVZBj;YpQ46{aQjl$K5W(EYGFH={%BnqBzXWt2Mz*OZ+AE4yuMMyR3iE;%yJ*3)K!I(aM8DO)-"
    "QrnEtpgZ~%0fg$DxSq_S_b6>nq=WO?*C{9|0=QTY+L@gr6Q-"
    "6BHEd?~0RO16jU~+OdLG5VLbBMVhr~m7T_*98=re}<&ymNB8nw|W2zYb={7eM93>oORVcs;_6=IDs$u<K7^pL0U=jUm%Vp)b#U&Z=kAj!qEYoX"
    "GdkaSuSc`db(K*i>g`r9`3_9G6o(ofZ|dtI9;x7-"
    "5@t`zT`!BmK1NZ;WjfYHCPFVC=~nVmgFJ<ek|O=lV@tSKhL8uhxTr_LE4u{`Mwrgyor7QrdGf9hWb<|NlE78oOM03Q#RGM`n^lyVE@?h(Y8scs"
    "gAD;N(%<mX$W*<^^Ukd3&95UPwyK&C@7LPK1oSq4Z4iU{nMV&}{Ki3=?be_F>e1MT;r6>#MSdx*XmJ`6^|q+{{j6TSi$%)ncQ0_DS=W3PtRBly"
    "A@`kvX6Mhgv$sm$6+xmvb)}yzooEmC`?-PpQq}5sL-8lm?wo{D)41{-"
    "xh4DYvgkwvO^lvK2~5yWdd1WaT<uSh)ft@w>#ufBh#v6V0#`@e|E3#wwaCNvC$;h0k6ngGg#l(*pCwdsek?ooR+qK;fXAA0Q(3g!oe+4M7Z`kv"
    "Eh6R-i$EMNfHlP5z#rd&-ec3WqUO$jc60D_jufMVYa81llH`hhjypWrI-"
    "w<B)kW$iWT_WHBvX;3;FL?)v*&VLrtDgUnPE?s#r2%6DE9$%t1BYZQ_QXW?R8fN{e8n4R*rq|k+ojx84hHy#vY|3G*OXme&6J~p;-"
    "t1zM|6n?OYGe-GQOV~!)bD{hTdD?|I!RQdvL^gBcG>H=Fji3e<O^eK3;~2#U;}ldSYIS2tGXXgait0c^A+L#d9NUeTAT|LxJGF~fxtFT6dzL}`"
    "2XSp!g3FXwQhsAGl2dA?k+PXaHpOJlj$qBTfyzY@F0!|Ycy-aUtxYkxOusMzj!gj(MQF>%a2;AC{IO$`Z9*O~b(9twAXg!+$#|BNBs;^T?+laP"
    "_j&H7(gfvK&1`|V3VZV^%F2+UBIukZ0!0{gfV7;8l4a=J8LP0+DSAV^lF@4l#~9eSfzd_0dv}WAalBFtk7tVEm`fx;8J4!BDK$;F-"
    "Yp4}C7~&HnjL%vXsj_ehTw1@`SK9Ber<x`ya|T;CKyi6s#l5;<CJ!!5syaA;;ox@X_{cT`EeXYFx)oYhYo<V;&7T3_lpCAeB|Nhn_yUULT3Gtw"
    "}`e!(jGP`NqeaIfQpgkUF^io1j9qf){EhFwqe1Adm<z~ZzwF?I0}EoIRQs~I1>dgQ8!5eh+<8Q=I84O_(I;erR!-"
    "A_tQQlGNZ$~{lU)bq_|kH_8E{gOY%FhLT95wFudt0bcA3SScgbUOc1QhTOb{Bvio6LD$NAL^DyD?!d8sm7oaVWVgiwxa99Mx)z8-vf?-"
    "UjuFD}9ZpzE&VImlAcY<LSX@qEDP+?&gaqi;o<e$xXo=g4?zNVUASYoK^_lSb%dUCUuXnFlK^o^;!hH3s_27wiX=`ftjZT9D-q+`qrjyzw-"
    "m@UI3b-"
    "G?05sOKz$B{0mravsFV?D78m$^mlh8Sz>_~6Qe4T%@aVBtVwf0b&&9uOb}CHz&J+|>lT)!C!q7H)v{Y_|$2e<d9Qhlm(8nCT+M?c$J7h8IyCsD"
    ";H(v4r*^B~)B+#d!h))FG>jC<;;)8(T5xBEJv6V{>!80?<m|ClFnQQ6}kIp8e$h1@$DU*3IaGbR#z(BQ&-!Ovrl};;>gZcHJAu32k-"
    "Fz;B!o#IAIlJ|_*6O)DH8Qqrb)<EE(-"
    "`<5R$ZR*6$+L1P(9cF1Q`K2!e(L2Q9EoKUxcic)Kg>Y=Kud2r!i@@z6hX4zL5(wfs$l@HS;y@t;<L?sv67I5Y*ry%*C~{fn8DkU0K6xLQzJ+ni"
    "NJDL}5E#Ye5z!UCo-XecTeR7Qn|$~fTulknQ`UF5lgX^RvVAB6o<(KOB2+7Ru*jg0^t=f|TZM=j+r%Zi>Dhl3c#mgV;qTY69#PHt%qlFr3T|Ai"
    "p%@jBtKV4IY;9E;R>msmr{*h1w@xU15O8X-"
    "=v7MpULAPR?}SaVld&xpDL%UVt(hK%w?EXzQlB`56)=j{VXO%7+Ahiwwc){0Pse4=+ep)@x?1@}W8=?<I6u{9^a(Jlig=n0OYIjQsMC47FQ+pc"
    "(f-"
    "uF2cs}TMCK17p225T14T}k%>oMnN|DKD@OKe{+wk%D?W$C8R8*s7uih;o$YwTA5q<}D>f~EEo(Y9<?BG!RHsGKP4^Ze55DJHpsPoR><LCN>G9O"
    "A5cn}IJOBiUkbO-"
    "1=tjvJKA=~RsDY_L3rm!~d`hJ*Lf&*0h7v5M!P2v@T7(MYZ^VIMMoiL86@bSfF9qbqKC%(YZ|LhY4{%&N<CnIA%(FxDZCX7HyEz)8m3j7Ln4_W"
    "-oCOqm(N{Co{GwZxdX~r`tbp`RXlhLd>lQAbtKRa(NP4fxQU6Em!rU+$H8F<;hV^NAvxTMV|yf&Zk+I+&xZv!#|moaX&CT0|(L;W7nt2>wqTo#"
    "u%2Z!bI5EF;U-"
    "|G;+3HUuB6UL@QR!)+CCyFBS_QTvi0~3LLP*glRDon|_8n%sfxi>&%;3C=Vt0uUtmag=m$ncJh!K=DoF_5I@y74dhD`zg@MV=1~tEO6nF8ds`D"
    "NkI&=)~`l1BGwBzy&JKIg{5^NF@&wS2iKBs^Z5Y4Ut&zxk&T~2SS5Ih+86JYHL#=h^e@mOb<S2$X^f2E8Npg7uDDrNjAtX%A3WiZWgP)sf2d{k"
    "FgWHvMCMN=dhc=l!$Rrj-#YKP%Ks)lj!K!6SY4!gB8Tsq}Ye{LKI4D^-"
    "$!<I;o!!1!pGVwu78I4iHlXs6Sh$K4f7vD8j<_6=rBrP)FqB3K|>=!1(KiT>hA$(CQ6sV~33(8762Cq|ZrzOq<Si>0H%1s`MRQU#0e%npD9cx!"
    "$VCY2=GsW~#69J$lC!+w6q0O)O6G?K6j_U2YNIiYXPMR$h0KnUwKrGAKdhM3<nB1<*pW1H22poBL76nslC(leP8^&b8iGl7bs%j%_c9(DXziOy"
    "feh%@BhXuC{C2ewNVMI1jhZ($Ad3te59@#|TOC4SyqFL)2}YIqB+pA`z}>)26o_#wMrtmYWd((x!=K883{@bCn+&WEc_ux;>&m|4_7tYeF%^rY"
    "T!R!6G8T%DbJ`gf=fm>n6R`QL6E9Tu-"
    "j+W)B@08j)XhMZx6uM0Lgsh{q0Di_Bo!4DoVap_vBkv+El`V!}vgc24O0$@wC58G#i(p%Dxa>24EkgaATfFm<%GiIk=3oSnImwWknfmtUd^5Ht"
    "ko;m9X-Aul~m@a7uZWyaC;00yV@G7ZKHfpFdg!p8@dw?Z!fbTHL3)L%`QNnn-mH#Ji+Vev*@wkz>q53jZD|LJVjz;@J~jMwI_Gy#7sv0GfhBK>"
    "o?q{%P4WU`p*b2ADf*2yTwE_cSK>wBQUE4#iaxdKE%-"
    "<q9{AX3^iPFCJ;X!?Md8=0B}5pxIK6JL@&SnT3kbN~@QRG&czA)!i~?xds$L`O3W9YF{&wRqIqu4+Uo6k<daVCJ<FF*TxN52}z-"
    "&7|<$udQl2tgi@wL{&FwZ#SJV?NN@_u#Gb=Zu*OmozGmT^prNVEsR2=8OYP<lrurddf^V<4B(rQD$9;h?r?lKZGm<znMNmxJ6QYuRDLwp5G%wB"
    "NuU%ZA1WX(cw3WQ%U~ZOT@V>k>|}=_UNZ6UhzQg&#CA(n7%1j!+Vy9bUYYt`v?^>>$@fb&7RsgS@j51#ZGy|%)TeDzqK0yuce?rE#>3GKg&oX+"
    "f_+SXtC$44IU9tWPU;s=5)lR($kXrS!O`5R!UD1#<8!l_f=Mar8%KkY0fCqZ=S(mrQ6ZD2m|(7$uo~Jvo+fkzBxB;`UOLAR=l3ksgdukVNb?(e"
    "YF89g=i=|5#=>zu?cshnBGC$}d%F4)SgS1gwzo+2AU!$Fe++Mtm@A6cDs_N#JcJ~Z&y4HG-ZpXCKHLr6?uM1@Za~xN4@0l)%12_qIt+eNouR|;"
    "<9FU)iaFhcd8AjCh3{_v$sReLXoJ~%i~|#jQnc|^tO_FGnIiMMiSmQFL4_c41d@4$izpRQQrE>m^C5*om4VRg&BiN&M9J4K?h3hbA+l?Zd8<Ge"
    "c^G8~nQE<Vr{&M>#lXrG_h{DjUFB>{w_wt#u5|paBzNoEBHt@!*;kd2?(8&S?UkMY{k_T-ikkuT8>h3p@22IH^FvNpaTkj(PvcH%PM$XtFBCPe"
    "OMXr{X}Euo1%b_C<JX$)UDL&>+g(FOP93}eIDJ@Mia2CFKX<dtdou+EcBnl<?TJ5YI85yJzlg+N_+Haae~4xO9tcwXDgOOp@BO)#)M#0)Q&!lU"
    ">OKN^K~osET47pr6&&7z$=L-{a*3Q}tJU$Bez`v~8d6UUDK8DF^O-"
    "nUxShQr01l4aS<u>{n#D#WC~}C(;1HPldp^~jv?2bW4qnP1Ce*HC7Zu*a_}gkG4vs&q_Hy%sI2dh+?>tnOC|(x|WI;!YR)kX^QvUJ12h1Q^`SO"
    "qlZ!mic8N{JQ-"
    "}G;}%$F8W(E{oU7F88rNXn~07^5;{aN#S&CEr9kv8*=<LEwz!ewbx*fES1V!*yR2t6>AxG{hS`{XQ97h^Ok9(jWk<EVfX3Ni?ezPaskRN_OsmM"
    "wXdk2V^p(eHnX~s=M9~yOm5`Q{rP;4^>E<vdzV$F|*F)fJFKq&gBu|2|HCSn_Z|``lGq1mdPf~rqfh}u)D5V<R&?Ay6S!62R7lf^OyNT8w{umB"
    "HzRRxIEA#iX~}}17wrsiG2$J4|=O$h2qJPW8%1}C`YIY)oOGxb0&9oRC>HnQY43K=-"
    "`7b8+a^EjHdG;HqGEqREj)4bM7Y>0Wm~{K_O6XOS}sqOcf_CI;W*;dV>~ia0Cp*pArnXS+v0iw80dux(qw#2eY_2x`Y90+CV}yQ5puDcoqGX^b"
    "$6$5aQS>hiUfA0+b|DlVbmyBx(r;-"
    "8U#jL>|emN|C`<or`<k<t|nFNC?QTG&0xFz~ol`*|BSk9MX7|Fu^Jo&xMlhu3e~zfeZ;BFesmJ5{T1+8Ye>8F#%O;DC5k5E0{ArmF`33iy6hS>"
    "~kFXq=LjuyFney4207uhSh9I_$ab#tO-xf4q+BV=R9C(?HX(%1UQ_y*(CkVmnChu8OtKxD%GV(#>Z5bmLUS5LXAq#Bohx|Ks~l9XbIfDLX_-kN"
    "BrZ~Rj>$lB5VIibVY9p9mfa;QtV1_=M5@Fc*QmG?@Pg?!MMDj!ZDG+L1l_53Cvs-"
    "#nfTBp^Qe9L}fO*!UW4w{xr12A<OC3v}_O8wqaSTW>7O670_X|8e@2i&sEVCHvo~Ep<saZ$*IT5A6L!}u0xdbuXMrFp7hX3t~drwzSl&l)n&_~"
    "ji3#Hf*tS*H-"
    "Q(&Y~j~^Wgz*>=l$T$8#0tUVUAQZnk)|>s|}@R^d{cOkxidTIDZI&?wYHu+wO(YrptuNv6mR$?&ww8L{mxGLsBn_nA%P4rRZK2ftcb1OiaY;ai"
    "<Js*&`LhZ3eo6^x8pG4pknwYj3VfXc$h?d0GD5&>fEi@v}HWcH_r2D3v9(&Bi6uUKP07&g4aN%{mubD2f~e($La5n$A%Vd=Lhg7sBANSy4Adm2"
    "^(|Je#52C@6wos|p<sQ3UdmcxEFNVBa`mksx$!lVV7N6%|HPZL^ydwatg}DOS|FSy7u=QTaP5;)K+~sAD&T{R|NcM-"
    ";V5#R$z%FK4a}oWQzg=(%$G(g$d9A|E=WHg$2{R=3lsXR=}V3fVGp`c^xAi;KFHwVl2I+zvPUaI5`t(sT`x9V(m(CFK+veyZ_8F~-"
    "M)j<0R0TwH=d&oI5|cwq}Zp4fsPE1~QHf2;)dmPk<+Td)kACM|`o#;GwkNL^izQy2fsG`p~R00)wuMn>*=0+V}ylNryK@G@OA>6*X_J2r_m6~H"
    ";{_3xrbN%}B|_`A5<R4oo|L^6Be4HKZVKh4M4@)K9^$JfSSzwe8+`E<aeL1x5xG?SmtSlIDI75sQg;5HvmX>y>3DXa7JLc(&U3Z8pWY;2P_=O2"
    "rrdr^!(FpC0=Mhuh)^pHHrM=gr}-)K>^y(repqBt&_-B5d4_o7Jh_zlD#QHQDwo11`5D8WO1uCQeSQ=YY<1-"
    "fkj75x_FmKkK1aTa7KpLl}1lq*mdgvy-tp|W0MFQoZWx^_PC1b<8lPlj+$NAOOZSiOo%Cpe0OJ@|QQL;~s)Pw>-"
    "2&MCL;i6^*Y8y=KY7Z%6+q4EoraX^?1XH+hm2R!nH*_V^$td+YgCl%f8ggCPVANlf{`tyrlw~j31Y~F>di1zu^_;-~zIjJ;TEYYA-"
    ")V>{v3Yok?KY%ERo$9>6RM+qN^@~`J>AW1fI_<|_Ts`3rKxtXRA(9|06yszBLMI6FhsZ8a&^ZztT>0u7LFH^BGBs^HQ8X`wMgP_pFAHivIe4f#"
    "qas$v9`4R?M^mzD4Gljur>9|GUy}rn&8vS{B1mhMD?t*$Ng-%!(hKF`875ShM3~YGiZ2y;_>|hH2SKIC4NxiWV%85T)a-"
    "LobVP;PE#s%y;^Fl2^IQvMhMK+fx|J=WIqKQUze>8ErgA@|^C(E&2|z<H`$UDRT`zlq7u7iv9b#!FFB?tOM2d=5DF_^k)_^!2*^9D@H|X~UICL"
    "&kK{jb%dY%e%%d&2Iourq9#*hWBxNdQg2&{XqSN1waWiqv-;&LQ%bidEitm?dGqd90F*9%#r#34UVX-cYoVh_OFsc6Ud5(GcCXEs!$a>WTbam-"
    "OF04)W<kBxVj=~PE4_FcxO%b_)0?`4VCkJ1lW0+`rR9JkQXRt?WKy1(e!rrl|(E-"
    "_p(+^LsY(h=NgQ;~qKbLU6n&q%s{6tijIr?Ar4U5oc+vkqY2*95_Tyej^Pu8JSiOpybNn>VC-"
    "7=qJw@b{7f|NfVZHh++a7(ZrEYE3qqfbr}{L&5Rb(68_ceedF_d-"
    "052%lP=&77uu2EuOI#PyH#2XT6XE|1p66k0gNp87Y5a2F|PtO`FZO8b?m!>z>@KFU-LG4g>RRl<DQfE|eYtS8!BH0~Omw-n!USfj!mIPR?rv-"
    "6?hg(y&x6D$B9Gp$pT@A=807er%foP^m?Nh8}vDj(zh2N7b={+pxF|!d@Xzh3UUE6>itObFukn+P^8&?!*hc(uvSFljhiLx1#0w&oT5@0&eMrn"
    "fpWwT%Mj1s&5F172y)-pxZ{V^mN6k8GjZj@Ny;NBY;V&76;++RprgPYL2|-zp8@ACrV&J;V*gPT*2^E)p#WvP=q@AfXJ~`2H2zy%-"
    "lshFuO2b<Bls}?{mez^-KpWXl2NQ4?18-"
    "Wx;V%Z6}Z=ANBxvO+4T2sQ{q#_Y)m3PlL{(NH+lP;|_}XDK#2N6DIkyO`V>|fQ2RMTkhv(tV>h{c^f`|2CIJJ0&dj^$!RL!Ad_r1&R_A7|M;{p"
    "{6^jo7MHPjo5_iE&d)DAQ2}q}h)o4t$(}MZ3pH)7z_`eeuNX~|NA)Er^-s=d(I9`r;)p(uf1NH&&qToR=!r8H4|-"
    "(XRj{@FnFv^R*og?Zrp@&*cM?4OA4*y!=B{#OLPU^2oNtPo;J6pCQn5Yf1(dlZJiC8UHO;HN%7JesQC#^ACSQ<iOcgLgco4&ZioU6mpwF}62kV"
    "eBp`=F+H<9&Cg}m1?gAQ1iwM-V8-MA+C6;(`!z5T+&Ow%b6zyrU-la$9oWMFJ)2*?BW@+=G(WiYQG^1^Q`PJneW<^)8{5~5XtiYQy#$hgD))Y^"
    "UC#ACBWS>9cfT(GMy-"
    "j^)=dsU605b=@Z&jL9NB|}%+gmkVoHiR1}<^~jb`ZK61fYi@Cz?<Db5eZ$dLT*`pc_l2s6eb#H=GHU~DWzy*E?%>%cirSg#(7hnvVkq33ST%Dc"
    "4Y>AsR(A9Vo-`1Y8+hK$vH}gsvC>u5oKLsf9QHb^<vD^(=5V2h=AKgb=$S^DD9Ng)m=~ulqd-"
    "0t{jlA$QLi^VhQZ}y$%<k(nL`CvZ2RO=A^3LXI5p*CYlz3^Tc)E%s-"
    "<0vny!2uzfsVM?BhVZSDsru@`CZRnHSuD2+euAjb;{@aERBWKuj5)r@LZMF4DN+`79|73^l(nv2NJny#d;705)16A6rKFl!c0kCkQ`h$Pi<u0|"
    "X!Q+g`pLUo)&M*>+gjItKSLbgg%l8L%YwVktxW#}$p;O;yp!fU&`$U-"
    "jWTTyp4r^qXHLG?vkI*<F+UDMr#t!7fz>6a6pl=fM(wa>^E5Fcr+YW%VJNS8iM(ls_KeYYvMo(lwoA@sukJD*vYWx#y@05G$XX7i^3NP7Tw`8z"
    "mdd)_R}+15sJ;We?`WmN~cS`1Vzys$FgWp%vAdc1OlYUY7L)cvaCQa6@s-"
    "l@d8du+JJhF3@5l^2vHVqv4zVOAcUyBJFH>gdCuaMc<bdR*K2Lmuw_#c-"
    "$J$8a|fcmKRPPUOGk1+t4r@yo%<ULDzkL#7^(Rk;G%G|RjOr>;FX_tjB6IKt%N#^?{KcDk*mT@F{|xVP>SwT@v>Rd1M-"
    "NQL8vDYaEO5Ab0tp<&>OE;1x#8tp=zQlju+q6;f;Dk<zLL|Zpkm9s#XNMy`m<=@5YS2m`L;4?@I(zb*EO*$_^e+(Ct6DgDTio+Gn!O^iws+I{W"
    "Ijf|nsLilCu+SpMR!;arH<0THp6#MqHv%OnK|&M7>+BWY+g^Bo(f%5x%ZDIE8UA1N1&SVt2MWYX7q!I922#z<p<|<OXA5i`T2+}C^R$ZhS3JPM"
    "`#X-EwqR}uKzu~11?nqngZjz_^%a4=1o{$BEIiIr?Stx2%`NA&fiUA<cz=)0`#U!?t*H6MxgrU~7AMRq33tk-ijF5Wh}<-"
    ";fPjN^Sz%*@7iim<uP*2-"
    "j!~nig~)QTVU5)rdl+Od!&!n*pEi~IiRyxpfX@OIG_Qy=UT}X|yQ<>{t%O!Yt}gPkgtm6FjQ|8mDLo4R7q6`4m38P!3m1{fD>K9^tL~MxwI9`d"
    "1XFZuu_yfFRX&l8F6-d5sz4(oxpncWCbo2Ba-V1Z-*)H!J?{L!#rv&zUy!9qbWk_!FN5@wK>Y3(XI1h!N^aPD3Q?*i=!)-"
    "G1$cqKzuNGse$N7tI!#bfF0tnqFT>??t6P3Q*JmY86tz!ueUidDo~RU$C;s2KEIqWcuoSX@z4hioI$|2JR@Ue9#`CfBCx!I@2mlyq(qpS>Sd~T"
    "tQUwyzRyMDvFyZZDzXf?AjxUp|BnefUyW$w`8cD2dmOUiY;ShJ;FjJ{c!-"
    "=LZyq+@ee&zXNB^`$Nf5qF~?{Sz2>zoof1wlOV|CT%3@17blmx^eA@BF{OA_bs<T_;qbH|bp1cg6p>DHqiBn6$=N)7a8*373y{y|sJElq7q|q~"
    "2K@vPj59s|W|8o3R`A1HR_pem&~cP=P%s%%`iESXnc*h@y!)FCdv>^eXkYNHC|O8E*70S6?VjSEcqIPd(q)6AAFs3)4%xe)X#Xs_*0u$<c_7z;"
    "Y3nYcn5sU*97ShUA5crOB=ka8i0FY>VQ21lcaWa4>IHr^dE5X7Y0p`ONC68BNWbp;^78$4;f@dsc@#-"
    "Xy@dsM#c%vYKv`r&p*vIqPGHnLKMVVpgk4ICT)6F5^M~sw8fP2|-Ck+;VIZ;Ltd{ezMn(DE(PKt9t$Py~C??cXo+Gt)H!2-"
    "FJAjj~}#tj$EHefS-rwzq7E|AA9VN<!@gKi~aGc3-+@Mi!%xEE)CJ|IUy_&r{m{~D&2MaDvnp%X>8TKZq<Ek)&1DE)3RNg_MD}FPj*~QK6^S-"
    "87AEY{KU+fj8!lbq8JNtUy3M}>fzqIa@l*jH1}oAeOYr~TXR3Q=3chuKIEa-QJ*k&_0O_3_v2pHb8GHv?^|o{TXXMQV{7hXYwqQ<<}USdIU+F2"
    "*4)R|+{f13r#1KWq`4~-"
    "|2NJP(FDLBqT&yTJK^_og><<>?hL?x*c=c4{sb+loBj6(TAKeOEo8Y&tty6vya(qGo!$E%zDJA)4_8+9kc*;Vg<;=Wj3<-"
    "OBdK<Ax(1W~;Y?;_n~G}QDhu&d&!@AKJ;v&V`nPXR)VAxw0X4l1xqK-"
    "(8k$Cy>RVJgQmN2RQ$%tMVRT8SRjoT!!NiUG;i~1>OjfRH=6E)jvzwhHM(o%b_oBpG%HVe;12Xvl^iZx6F1vh_Nlw5}u~&@cI1}y=$XvUa2mo@"
    "4tj$I~+AV5aD$6{%ip(M;=W)+&xSGbFrrWQiC<~-"
    "BheM$vrx2UxvZ1k|!r&b7;${^MS~_Qowa`uKS)nnKd;!YS!Wdzi0JsuoA37v5Y?)evPuEmT(i$LO);U^e6Z4Z0mnteZq3<qt(%=3<`kS9ff6+q"
    "TEOsFM#hfumq{JyhG;9dlSc`Z!@>-"
    "Q=og>LbWO|w4QOVffz<tSzZg(p>Bn_d}Vv=8B0GYt5)`cYwe8Zc|VWynu_3Se;ThOOPMFh%m71(~M)L~9(*nX3m?~gf|>*Ja2_fB@PS>W;E=f0"
    "DLQ40=1OO$1!inm^c&~vaJdfVG#a)#nkokDGwhr<Xe3gulxo=k0Ohf{{dpnW*Pp^Q_7*M;V`Y)h*C73E1Xr8eu%CuikfgsmU9?ajRG?|4y-"
    "&P=~$Q}ojOOwcc^`WTi5h48WkK`@W(vlHO1z7YM6^HU;7g<cg45q6UZIieOZBO<H?2}Jw}e^^{Fw~?~q%_Pw&YIRl8NJn#w-"
    "1L}3CuoNlOaJprkTWH7Ll?ilG~E?wf|yNFM-%9<dMz-"
    "B;s%1nUL?PfWoAmvAcF~BCjvI<W%~d26K9a@#<lIWT_ffuR#YKN*(f0mMTt}Y50!4pu7asF4yGM>9cE^&=0zZ#!&Ew|6LgS{cf~;;ouS<n$$sx"
    "$j5b2#;UCK;#o^-`e?FAYhto<tzoZtviAi3m^3#<kcCD%X5%;e;*?aYw=U2hlL;T{9HOe;W3T<jk*+|540q*BY9p?yOx2O1SQ-PS@IT4IylNFg"
    "sRVhVlcLFI}jHTF)p_0^}q-V1FBfzl3h$JO-"
    "$d1kEIrw{3R&z1MuL`4dJt_3_sHC%;s*2`DahTK}bh6W7>netb1cS0LBx9K9C=xN8U`OaubS`8$^0%(Mc_Moiub3(eE{$n9%#Kt9$Wm36n>kx;"
    "`$k$@%oIKLO+^}zPE)U?`jGl)xJfUe<MvGPE3NBJ@rz1&rueNQ2>RVGgVdn07=YnU;_d91v?i;F-aC|X_!5gMS~Puw%EL{k(&-"
    "z!snf;C&hH{en-"
    "0T70wqPvc`SXW{%?NmP|o4y6eXuU&78|wIR#w^@S!vSfHXl1pPXN;+VD+<T4X0O@PaGEREW($Y#<Q*7ZC(iT`OYUVw**~%0hkDpETp7?ki=>eM"
    "IZN==l@7FOg$N^QUsXq@Exjlw(~@DlGQiBa6%jM;^X^75jqJiG6$?V)*8q78JMx(2I69Ow5#T@CF{HD8O9Cavd&cEeEHFIjYZ<WJMNUGUc%>4E"
    "P?8ouIWu@Fwb)!=(h{c$3zEbpiE3va&1XSDE??>2ec2683Kr6|#!emK`sT;|m_)mEAW>t|_Ae5gGq}$yI(~_dRi5t?(k8Ij@c~Ka=~Ot`E<{Ge"
    "=f<;vx6_)nEU$U;i1%eWUXB6S;30o4UJ+WavF`W-)OqwbVsH7Qex2OEob0Ip3TlD54T#KqAoSU1!V1`v|ghvvnx#LFD3H3>-"
    "?28;Zj)*Ov(UE~;M0&Zd!6#z^Kx;%hh|J=F9QrLd?J>qj*lwLN6`JIuYx^r`?AF@^8!g!`iSSY2eFKzez@&pkmbFRq=f<xJ{bEc&awNr)O07b;"
    "}OqeON{GH-0YSS7Rt^nLT+J2XVgfA4s*mBqJ=&X0e`-"
    "`{x)xEL%?iiKAd4(G3eEyBJ=3ZQR@g>hBcqxg3?NMF9;Pn>q8E(a~d>v$gCoJ<wVi8M*&jAFV{r_+c?V3Q&@NvheW`T-"
    "%nqKYRl9g%Aj+^Ndp&Z^>h2pbZAQh97ukC0phKL}eo8#~fN!L}&%EX+?x$9jn85O|o$9}gvEk~oN?t&6c47u%r(8!@MljSEf^tEGY(TS~Fl1Oj"
    "8&R7>k(I)y{Uri(JFL{X*lENf*bmRA^J@hh?+HPzMOYh{%$GlkI=uq%lGQ>>~>=Vg~LEyLVVO8jWTXI^<q)!Lz9lu!p1T(cTZ)(Z7G1zI>Zc%k"
    "p}ZS^&166KA^GH=6#eHr63JMbkrt&`ccK-n=>z{J0ydl#)Hv2NUWmKf8OME_2O9{#QEM)a&rH`vnaqB<2tg)1-"
    "UcN|UfZ(|`vnE?WH{Ci9%6=&V?W>9`CU^N61VrBO#1a^Nl|5g=vRSodas<OaJACGn!_lqAA3%aW`v!<K^vUW_29kq=W7NLcN4H|o_xROZm6NI)"
    "4vpeB`(6sB)CHWbHmaBD?->z>Xx9rk3L-"
    "(latQ)Xf!p>LHj!>tMw@Z^2AG7kU<ZIP=QWE`5^cp}eKVB#IQQrJp+c`Tn%6Po4??3s1U9;cvO{Hp3Sg7A9bgpVHK!qX-"
    "+G>%TRH&v2Z7OKYHLDx*b_rJjr^B&-"
    "6Xj<Y^Jjo%$S6mR%FD!dq*3k~0JCgy(e^rTF1s_u!2~GXYh3_+@g*j)?GJ?)K@5bkJY7du8IjNqiXg%uerG-"
    "I=_{R}i>sk18P5iF#7M;TV65_eiS>*9(j<l-I`7?OW^nYg6p6uzws$7cZ-"
    "!%5WvOGQf<5!PE1q4c#1;}7ylSG*iBux`e2+mac4S8~l01p>3l5BGswnw+df1{O1z0!dj#oQLs<lMIMI7OTa3Kn9pz;$bh$^OIzvg91{Haq-pQ"
    "SBNh`hD;^gx@&zqO}--tzwRiEg4hA75Bem~zRpUFtWCA(7`!AsO74;@>Jtlq|A8RG2fM^F^VMr5a5gYUl{Bb>-"
    "rCPAFO9ri6=bzPFCoPQ~24=dhRKlIP#50-p@N7g@+Ozv0jm-$W1rnjpV?*`GNnYyPtLH}RSz-2@7gbi&yz6z?zCFD#Fb<=<-9aqNaVNkN22;-"
    "EeBVOdmIJ?s{{#pnPn2=NydchGdYwOHkvf+-"
    "&#%fGW+ZN!8WsCu&&^^DW?=be~nNjz>^xVf1oj%u(>vZ5`W&PsA~$#!FY9FF;rPk=`S@VBTGm1~eM*8i|So5J^`Jj!9&%#B`~3)Ke%<yuvk`8v"
    "Fc<gbOUWlF4E9CTSCr$+3k#vh%i1g66p{=hB5c^1A?#f4Qt4?sv$u8inrhS`M(&8d1>7>A*)egkCNx1QNl$kx}2MZWIRXrzaVvrARQc-"
    "K{hRK~P5Ax2WSjctdvict%uEU{?0HYN2%d-"
    "b;p6BVDXY%^wfH?Kz9ykCS3>A5PZLgSl6?%UMUSK23zk#5_n&a`*oWim|f&QeuMa~vf`_NwaBAV~;bfIqiGT5J@D$?u>tsXKPX=Z0FoDYA;V%w"
    "xWP!`LNzi@%9F3zDwsc$sKaaR@Z?dm?w@9WQh6#6{e31P1GHp!y>^O7XKG9qwqWF*uyFJ@PZ>$E#}p^CwzmX1hRS>|j*4A&16)e7WoGsa_TI%D"
    "kviW$k#q_RqesVIr!FMYyQ#Z<_AS)a6-"
    "c`TnD7uoo9tkQOlHlGXX}?^Q*cTtj<ioz~`Gi!SC(`^_&cJCPV~9uy?_LZ6G8C3sx<<I7Fy^XI72ogMLH>L_d@+SZuS%k{4qWNI+S?uS8QHXT?"
    "Obosy_$Av4n;NHOHP)cGrnWE2~`dwVXqK>J$pU|HG3yz|PLDTg&Gsj~dIIvzFuQHALxli;R!xZtu{AePKg#Vvq4N2v0I{zkNsP2tkw+wF*gYxm"
    "s=S4;X&IL1_=(yXK$94dbWF=zLbl(Q3OCf&)f5zC+DrBYl(OO>3L9}wGR#Y&p?4pxv7diGGr*l4GCwhwGbohQ9^-QJO>3ZI`-"
    "~Te`4{~J4joz1XUdV8|N`nl`Hcb_I)3zVgqvDE4U3`C?Jmp+MDAMeU(j?#waM9-"
    "Es=9T_kJ41N6+7zCdDriRKttm8X`kY8xb6ma8IvAvx$W0+`X}IvFq>t2dg2w6?O_-"
    "#d*3|qiZ#jO*b}esiP!eTb9$p#v+?4{d)dw9QqAq+asi;Yw^fK~GL?;TWjCW+%J|eRCrV^h@i014YifE;6|Jd50h{SEVso46!=W$YCyIQkT&i?"
    "ICCDc6olWO?YGUtjP_vH#wl@7uUM-"
    "a|Sh__OGnF4&<P4=MtR{Xi08m3lo{zPi8iK4u*hv~#k+;iecAHz`d_t%}NC#JD_BQ~iP^M$o0!3#wx>VxPeeu#)?a66Kgeyf^y7#KQt3wkIZCS"
    "+n5wijj3=v&?Az_P8UEfbJx#g}Gag@2a!U8+wGC~^?#jnA#=0h$QDKpJ|eW<U8`+5%q`#0eUj_PZe-"
    "HNRurGHEA6cY%sa+6C)a4rr{r2$uqbH<_!`d+aC_kS4qjK@K(XR#s1SWW%APNQ4_`jm~-l1{Ts9MdRskzMVknQFu-xznt<(bhdyE-WkFv7uTa8"
    "Xb4nOLx9<3n%#>Jd?$|E6Ug7ayTV<+nTatJ7;JE#A#z=1IV?^y4RFXRsG4~qEZ3Z$c2-uSml22NnfsiQh<AiHOrqZn0L2RwjsxtDOBZT0CZag-"
    "BX2;a;MGdeV54qNQ-*sqP|JRioJp4#|EOY*GwSy$Y5bVq%}WO$K%c`x?Cr2c^}d^qcE)<j<3#j;(8qce{^@2I9kP;KJEtJC%f$AE+*(F{ZaD-"
    "?_tw|k=q8x0pYIol#-}Nte?KmH*MUCB$Jh|eI9qLe&!4%U-70*<XM|5VbrzjT$U-"
    "ia*4@9MSn%)4WYA+@RQ~#Lz;Oo&~<REjJ)^TEMJw1AV8x<NyOzOV^zdZNsX%K$>3haNy5Th2_)_ON!}|_-9;6r+9Qa@p3LaCn$CqF5}5nG0-"
    "h8IjeqvqAD%R|xIPO<au77RoTW~>w)5@}bxb8QQS}_B6a=|R(EGa_AUF$DJ6X;V6?9b4bjVhRPfhMlcz)OzTHe}IsDt8P%X+EYA>G%v<@?1mB&"
    "?1fFA`&+21PpTL<#v0l%k{xU{#eB>cthJ#hd9s3m)%bSEY{iuH_VQJ$~P0JrVG(d9m=6u_BV)uJu-vLy~}OYTC4xLu84ru`^BgU6Z4n2w1U_H>"
    "8T78Y=C_SqC;VWeg*Y#&TBq)D%xII)DvqRzANY2)JIHWzaNH@CdIi$7I2woI{!bJz(0HGwl#S0z}xQCEqPE#9E3-"
    "I4m**S!;frj?*GT#m0sMsh<B98CH6xiIH)T&c2I>S!4)8cbH*BBBpPV(_hEo7oJvplc7=_l#&UUWSc0--VPR><22`YRk*?Tx!c!=;UhX9{$2H_"
    "KoY9R_Xg=A8-"
    "|~+6rH`Y+I?lc?S_0<Om0VYGlpAn9NU`mwRsy5x%r_wAO4+}9&W>M6RKN~)9+y~ok)OX8x2bd*@}c?y8j4)^6o!X*hm`(niaGbl{ZKAUw1kyD7"
    "<QCmeQEa1ojQaNT)s}7ocO?SiXm&`_Ru6_7`7!^O#i!6kk5!L?29k@-E{Z>Ql78i-RmIon+jXLjO_-"
    "&FcaQdfr@=@*7seb86k#Jh?uXFowE6Ej=^$SEKvHJS?2%dm{-"
    "Q9g{&9<2`z*|CT=qj6Z+AJ&b;8T)TdQK|ZJoiqXMf*X$c?X0a1T^{&Bzda%oVxaJ1DW=gq=J~+DC9{qwR`=tSY;l%tP&XwptN^)j-"
    ">_i|g8f?ndnhI7?0~PI3`JL@*wuf&h4uQ*=NMCofa5(r)2n$7g@@Wv+PiN+cEK>MeaJ~E4DtWQ2%xwjvYBTZJRb_Nlmm|o8{s<M3DAh%f_qKJ5"
    "vP%scJZgn^S0E(JnjKOt_B(!)v-"
    "EK26%zvgDqaMKbL6l{3bW#64iN<9o69_W3bX#j6U@ACy5V*&5UezLu<KcwN(ZXO8>lWkQz9+OcABc#Im|$)4hlMqU1&=%h`N2jdB+P5pEECz@F"
    "M9!!q;RHVpY}3T7tpk@J<Ldlx{eb8=xWkH&jS1CmTI;sgMy94wKUi@!ds*WiTXfjdGU7(yRVV`P|H=t~;=P9aZdlo~&UZ<BMKLG*G&HV5qIX!!"
    "?oAq&UW!>beg4A>~w1Z-D4%^}EE#J`VMcnfF~Q+`WZbP(<0R$c3q!-"
    "v#Qxrm;T%1`wypnbj{Ivjp#JcPZ^3D{_S!Q}x14HJK@Sw5%yK6~mwlvi@cqz1Y1?cwHQC14^qsqHGr{FwL?HZ4|jQ-vu90ie`0D4Q=1a?{zy~r"
    "rTe7;{4Ni$bCW7g}+2xKYBLHkL_r9D<6cogp+Y!AlV6L;(h9NYY(`Vk}Gj)rzQ%ETS76GL%)kfwjZvLc)Yq>9%Q<Q2$yJ8vM`y|0%Z_h6YYO;Z"
    "aEwgBG1h`fut$xwdGyfD6|n1j?G=8gc9G?)v0%dD!kxL{zF%&s?um29Mv&ZofEEyRe=e{h#fofqady)(`IX08HPmp@Z=R~B0bV{XpYGNI@WP)K"
    "65ZNrZrK)8_JA7Xmx{4G-"
    "Qn=8D%=EBwpIiB13keh0sxS*x7m$RI>yflGw?f$(_{Wf90h6v~BI|*d{LTE~bA;JkbQ<HmWK&=Y)&IU&Irdn_*dm8xP+dnYDVFy_(HpXQu63S|"
    "_ijbARkyTHCp_4C`R)5^}3-@8gheKbUiP8}XoH3#hP%`O{6A<UG>=V#}Bpa<PgZ-JT*)V%g2w)<WJEOw$YPz0h}lQ*IdewCYF*kOb{DPNW(7Dy"
    "vWJ3-#%*K0E)6T*-"
    "D%RoAGQN+;;5n2RwMsEivJgRYEM*cRe5U~$T((GrP~$O^iG@`8WqiAfl4O~YvDeiJa}Bz~+6*pw{L?xbqrfpfOtR%Iy?nyPLY-"
    "4Ban%$(Oq#9uq1TGRe475l>6j-4W&7&}IP_e4JA87-"
    "gvP!9&&7<HbKal*fQwpP%3A>5D6fZIRa{@4E~&)?mw<oTPvZ~iI>BxRSvW)z!9>Gw0AzkQa{8mhbmDAz=wzKG6ZqtLIf5BVFX>C?AsJ)rM)vRW"
    "6E+7ajBsp4l&U!U?fPtdCk&2X~pCCi{kDG~xnggf7qcZ*%voJ*}ZM3OtHO#3pbd|7q>D9`Nn(4w=@oUoNYnpaf!V84U-&#|-"
    "T{lL$C_luupK`gE4JMw6fm}b>~LF9#w0wWL_SQ7BP7@w>=ULSmYioI_s6CKI2tDigW!E_5RnA;J7O~ruG)#MwsA6y2ovP)f*8OKpow)UYC7BXP"
    "(NKf@aBow6K?<nnE*}}m2l<^`BkLd5PnGd2s>F{`EMIOAQ%y-"
    "4Fs+0#vAVzSQsbBy_JV1#P_gKco43g@aXxc<Z*qcjcM{ciO0j!7NXg7#h(GiG6<8#OSt>=i3x>3ZwctrVxY|pG7IaGL{q`H%4jBz9Xfnzk)ivg"
    "bA(3+C4j0ADS7Mhf`1)YaN_X5jF{4a51iBn+8j{elhzx{=evTYybkkkW_`7=m8a!?N6ZK>B@Vv*w%5^^dK*ONTW{o0~LI9Wa<mbNN<I+S@@x@A"
    "8B+`t%LxDvDJQnU0M3$n5WS@~$XcB-T7fY{J2mZoV-"
    ")3T*$I!V*ArD=MRrfEylVr_s%y!7?o`MhGGwO69%#_h>S#X+gsH8xVwq{Ri<ZKQIPhfJz{(e+iXd69wMY{xr70aU<iT)TKho8*=FB-XYLur5?9"
    "yeaWcb}&crhZXPP8l7YFtR7$N;U`{PCHpKZv2RA>1c;UNxHkj8nPn{d)3E(Pjes*_D7d*4yA+2Y`3T~}vw?Q^T=(M<wF<>ZI)1ZO{}K95Tcvhr"
    "Ths0AiZs6N0W+PxUdMard!`-w9xmJ3^7lH0|Lzyl4NYG4Y?J9nnQrK1(~%r11Ot#!1+>~-ght*}!|gD4njohF+sNq-"
    "&=A3VDCGx2`}2f5vR{hB=Gfd^pugIVaN?Sij|rvm(C;G~PpAo(*Y`}gzxRc@R`wK13a;Ru5|w=5F>Zh($^CvoP1kPfPt}c|PkOx0KoL0-"
    "u`9*@KpgQ82VA2TWHUB965)yj6LOlCcO+sc5<z3;E@Cy74GGYwpF!8IhQnw+{M~&|vK{pQi1(Bo?>S?c5664v*zulfU>}5?KMP>Hs+b_vKU5*o"
    "-iO>z;lHnx!V@WMNB>~_d$&H{tj|ZJ>C;a3_do4q`PllqQr2&WnRX7x?5!_tA-"
    ")BSg?N7swa5iB)80w?4*sW);QxJJ{s_v;hcz7Ntv|&Vexh}))VS()p1{~&;Hn}+Xt~xGK95}O0}-OKs9`Zi$DI<%nX_7RK)~Sd?Z-"
    "(2%%8%O|KOxIAEIaV`zbLC3D=PvgW^An9VK!LPO2n?B(f-Sh46KC=^8q7u`u<ju&2d0uYM11iO?C`jWMowA5n6G>DY<!N;p0A3{9M5H-"
    "(CB=!N%MO=ayL_r=vO6w~*PUGYMsy*eaNX^_o=vx%f-"
    "6%vZxl#yKJ_3wh$Pt_UG%Bik=Zpdp9G+Z_B@JZsA0%xwGtJ6f9MAQ#Iuc%N@d~W$1A^wM_a?%%vLW~{oNPs#Xn*xsA7?86{%PhT3l9<`nrdq4>"
    "?BC_ER~TIInrqv$D_AC!p2C+u%mG10shuUTqIc<{O!%fuHc58i@y9+V$}7t0?&523h19Bg&adD2k6xB@z^s6s>H{NyEYuZt0lwK}c2hX(^vby_"
    "|AL80yMCxyQ*SD|nYtqpfyZof+dBj89#`>aOYysN)FZG{ahKHA_3hZ}ICX(>(4H}O@@FygAoX=NcC7rh6PTvb&BJrM&%c2FomhQaH8>FFC7zH0"
    "rI!8`VDLffo4aq)JE)w(J4vDB3HBO)y8A)wyEXuB3x-N<kfOh7|E{WtL)RWEK__By&HS-vepLd20At-lrJ286vaYCVTfnqL6Y|=O2Pv=$CWPdC"
    "D_sybPF^lP5d#yLRT3tN=@BehM5^Q(e!1sF4BX4J1y5k5L9#GuIpH);%0~DXC>KO8v6rCAuHfXbv^PP1l0&%OtBzx-"
    "t*rFPriwAzmleHhsyHB1{~M*6lWSVImbO_F`reWW@ivEg6<<@yS;CI0Pj4SHje%h|Hu!)DN)i?uFT+V1VEKv>SNqG!U&8yQXzT`SE3?uN6CG!F"
    "V(QMm5E-&QWU06`rl_zod=y7z3CjR0DnfkmD_#cSMB;08On@mhP3R&k9Nwq`I&ii2)vYsrJIaS2qk~6R)!`U(@LE)#-"
    "^o`Pf~C0L7CaH^&05@>+2`iO?806dPk@yakxnw9gvatV&{1Shligx;`XU~XZXS?h>wrR{jSnPR?XE$pc<G^<#Cv)ai)G+4%?LfEhLO@t>o;L;?"
    "RV{?Y!h;mt)QY=vVTe-"
    "`WN5tq+ILCT$eA79k)6{y&J4(v6=D1C!)*yzFWytcep`nh98hNp}9GgSmfSZa!LxXT{gnLRQEyOVW#D0GzB2L!&Ldsxz;xYAtQ2kO7<5s`q?SD"
    "HLxPSpR$>Zls0|$sdtr6Ra8T*{(k-"
    "PCr??lk`v251dVQ2uSsnsZ1qlZz}jV3tLKz5Xi%cZ+8_;=Rjsnxt1_nAauo`(#3j#TvP8vWG4I=rsWaAI-TqbFms0JW&hK0ZEg`qp<)t-"
    "2&26(bi%{Oq+PoeUG@FlD#ct6PB(I9J7EjRZ^Q5}#dvMwwoOBwTp=*Rh!cbjSd|oH$FMr`r>JNX?xY-"
    "G#33wz=(D`YCwmm`3Oo3%8vNJT|+Mn?;d-=D#<5mbxzGaz5OcPdgI{SM<<b_eTzpHKwa7cf2fwparyT-"
    "A@7^~ejQ<EloXgM+I!dE3zQO2?I9bZ84DoPZb1C|q0=|YMVc7t3MomR<0TO4h<Daz3jyDcb=s%D4xB(~`G(%Jv=xuk>Yx($V`&17@zghs@<{A`"
    "Y@&RtOafnQus;%hibm#aFH@{-L~W{ud-<$7LIzwjmgt5YIKmU|?!m*df!-"
    "tA3sQgO%%miRX8ka?r2Onr)gtB9zV0Sdm@<y?n)8e3G&Mj_fupjetehy0L1{wmL8V<rv$;zc|6qV*yzh9W$WRjzgIm2%t}>7qRl7O`k!dG_u=#"
    "2fyQ1T#w8?5=fcYS`gb`*sSkG;%iDQpM|;`_L5dJ*w+1QiY#wg-U!bc^th$muGbA_Cm6G%i6VDC<|YxcD#(!zy3OM5Fh#O-"
    "8R4MwujUk@na6_Dpkc7ldwPDZS&qA(%v6r$-HkxiYrTUz*)mm9Dr7t9mOE`PTBTOdF-"
    "9Cee9I4lkHcYb$R7eMEgg?G$@)5C(P8Jse;L#u3{30Nt7uwI8-"
    "y$%qk1Bhs9hBMsMaSnmA0*JBj#%b_uAYYN1ZyO!Yg%#`QX8R~6@Z{QgmPQYMw&|MC_8=KK|V#YFrjyY$o>1{{^`!Mc)0#lls(>Hg5J4-"
    "I_cJMa&t-!RWi<Q&HA%YLT%bbBk8d%*?V4}m<@%IsdK*}b46Usc@;iZD+@=I8|lEip-}djW^XY<7Hbzws5K9M<z&-"
    "o3EC>V<#%8o5o1&{B{x=t{0YcC-"
    "R}Qz(mKF;tDl%G#u{D#rNPSbGq~(kV$PI?0vV4)K@DjfXKRAR)20Vz`}!;vG2BmDQ^Xl_i_j5QIvrcP<Rgv(J<C!9Yt6vIZ-heD5*O;mEsEZcR"
    "o544!O41aC+wJ~oK4d6O$!bXD=^?cB)2o*qP%u};*K&dwB;cq>Mruo`!gn^tPsRtLHYs~I{p%1T#@9UZgulCI*juBo8RP$ladNkx$?gy3OUsm?"
    ")3iMD(wn4lwZ`hem!JxNfVF6JIxDN^dgCD(Y8f>bJ_Co*^S3)k!TMa2Kto&{O&I|TaQNr<H_#L5<8uj>B#J%!k>KWj_N!8dC=uzY^6t`xK$ZT)"
    "mzsp?_9JE1L(3YDpVTlO^jsk#z8H;|d<zSE3cP)(rBz5h7&=I6hy9SSK9g_LbJ^_K)5H{51Z*=AF>*)(_R9p0^G%35oseQTw~T4`JFccOZk4AM"
    "%wBX7k{+t*;hZ=5HJ#O(82c{MNRHZR-BysUe!j6GMxZMzMky!Fem*)g`mA3y}0(dlCJw|w7g+a?Zp-"
    "O7$%^1@;RakMYYV>c09=^l5gmz{+8v)ZV#&(4!}?Md5zfQ{O>jk;{3*3Txuzdxmyt-YyX_!NK2Co{*0I--"
    ")#W{%9Pvst!mmMu|?d}w%iYk1?K;eBbAwQZKo&t}<&hPU1y`rChF`|A6&w~rX|*v9Wqx3B)g37nDdGA~d~n#a-"
    "0S=9@Z$a_SJRX2O>*xGKhVGsJC?}?y!jM!%$R}pi?-W&Zw_BY?C1X!;?Nj)OROG&R*-G-rNVw-I)e5Jq`uG=r9-"
    "ifjm_QIu7+;^$BD}hYq=QvyEP(k*v)K~^LU#0rds<KrjZFo{(k}AHisW=}<wxc-`oBLjV+2?B*D-"
    "2yLx?gdwKT#9(zS8WcDr3`rl7OY0v$~5lRGo_+xZA4-"
    "w!16e3}q#B2ZC{8eP7aww8zRL(v<Jou;}iSvN<ZO+|QXT3X4P{3XrkQ(`0cG)o~FA(au&O0L1bjMzAWzHTG3Sfq>za?eGV#SC75wlcJVN(!%Lm"
    "M319$;whqg6#(VUq`z;k)9^o@*u28>yb<Ks&Qtt@i5i?XM!HnhZcP>76D90w^2`Os$IqNY42$p<L3pzJ{qx*8k)j?u&o^zn3VZKsl+R-"
    "R6y<vYzQJYU^yfn<v%@>P@gh6=Umg#7j`CIIjDR#hwuAHdD%tkLZd&OhoV-"
    "#41B5k{AmAt;HRhJ`{S@WHw#5N>D6+$uymrGRC(VH!b_Mh!HLmq9qkJb`RFh`y_h-`+$h|8+h%rNX=PoSMTTPSx>TLPPV_$s8qkT0czk>-"
    "vC(ENfx1cP}<BYa%xjU^ysTff6k79T<@dgiUj+ZHrL#!M_t~tpaI^Ap#fw;94o5&&}qVwf!Br|Vp0zt(l3@RXEr3|AlqHzED6~*2qPSB3%sX>r"
    "xI>D5uXwD?FJz}7>oex5u9q{Ys7$U!u$0P7v@!MP7gGICj&d^ovK>45qsj4TC6n~K%S7BVoUqr5``h<txs+v8T<U=MZ*W-"
    "|vqR{)NZ#*%_&b6&Vpib>$LK1957P6!c%NBx+S%Kyv=gMXulVeEddH-I@Cf<<;SJf%+bF$2Bdp@`4zdVEEj<i|vA{6J%7^tqOTvz`-"
    "S@7U+ZJTIARMKx|>&D?^(xJBv>v*fCqirHMj54W31s#(X9C1kTU_z`S<3Lnq3I>H`*+l2p^-"
    "~kY?;(9r`#fv+P@ySt{f<q0I~6^qzEe{><{|d=!124Gi_qoVbRpTXyru;bds#P;1C_m1R!;mwdiJ%tsFhSnjDB>Ez<X%kRB?=U@8P2=ObVt~*C"
    "@Z>a8dQ8PrrT;IaXCy!aZlsnz!A!x81le0*n9kDYE+!3I&|;#nr$2?CRJtOs10(lLVA1cWnUQRq+_*Jx1Bp;7M5KLqvw7L=_d@c!!!xJVbOr6T"
    "yh?5${gkgH!h4P#`p!DVGiwa6zs@qOlt9b#EJ`aYdn8G;U(TKU^0?<0|yF-"
    "9s9iw8zGAd9lJXPj=3YLe?$0OBH7%x8s8x)vAUV<V9Yx$0&P@&=mAyO=Q;9G{*rGUDdd<Ir_eeAwQU6iF|h6t{|wO{7EHLZZh<gACFPfg{b0O%"
    "w#Y(3yyj?x}{{Hyi<%-A=+F>N=9}5y)r|~&et!-Yv>$5E-"
    "aGWETB3r*IC2CjHm^6rfQHZHmoRwdUpqwZb+Z>4g2bD$f6=9+2u7n?Q_HDQ0r#Q>Mq|wj<^zF?_2@PK@OdZ&2|X=i$_C8(089wFke_@(OpE<HL"
    "N%)Ic;rjqGWQS80n7}J7LZ2MCur2X_=kKm1z9CI&qnui2HR+<|pF$%IV$_k@AUV>4nMm!L&5eS4>MUM7Ha3J*wL4^>-"
    "rMfAXup{FC1onQgZDOZ+9}_nkuau0qhzhn03Bvz<zQgsP>8x{$?*V`u4%$goKMn=Zv&SImL8*=)B9Z&(K;FphFHLCxt*natRfrqcT%bhc&F*(z"
    "FMK>vt}e)$mU#&ovbh3vB8@xG|Qc^em%&3XHMbhh)j7=N7wrlcfsAZLQ1WQc?DTR7Lm#Xg7FJoM=Bnu=r%PIQVm?!>$>Lar)P1xfp0gKe?ngyN"
    "<-G-"
    "C1L!H{8cWnts{JXB<yzXIzA#BfjGiyNp7ZMK>qt#9?G(Aky;ovmswY8b*+8Do=cqCtF9ZI0<xhZj`E7K)fGdBnmnh0a#IZ~@wIX?8K91XJ`fDJ"
    "3RtEEGH`=$Ov=l^$z4+j63_t){b8S;;JHCe*j!aK<j0)kS~f*bTT?AuF?M8;)w8gg~y7v?A}ciHq#&mXj6;x1v_Y)XGCtm27))a;fCv_6R-"
    "bY^$g$CoFL$L@BN@q_jVwEPbwmDO&s9#-"
    ")>@Z$>o+k>r%|o%+ARHwAZm6>P__cB%V^amE}sZ@i?g`B87K@Y9_RUykpkv+ZX#+sNFwv)MMY*(S5uB2A5*Qyr8On{8G(4FQzIqn9?DZQE?N^M"
    "%cJ=z5WZeX!Y@q(Ul!19ko42Dl;AI!(<)7VW`io7&#ubhJwVzbU+MA8fXGx-NbQ>v@>Xwmz}hnt4|4)y-"
    "zxp4e>bX0sie&Gy)Aw#R0(JvN)|abmMQHk<9S*=&!^W;^a|w)V=4P-2?-"
    "@q^74b_c*VU8K4yd7^Wb=vJxpp?Vz;Hrrvwo?M(gQvA^UlApq6n>U-SJ$6jNSOtg5Zo<MEB<lgP(y|>&AXJr`<QTUyuLCwF9=1c-"
    "(W(%W1s@ifZOA7MbC}F_W2QlIE6eUsRMlj*rW`{R6!O10%dRRjU?~tkgq;MvIaTHg>{^o^9C2;1-$aNH(_Lt#t1{Oimkikgst-"
    "g65#&7nuI}szaf!6u?bTICwZL!<9i|58Sk#9Zml2}DLt!Ff2d)X-h=`#;5!vr#wjsf(5EaSPl=UMt6BOi$(A=$Va;QB7-^tB@+A-"
    "xyQ3N<;MZU7Iez>gKW~a#FKh>s4;1GBgb^>Oe$^yi00G&?XC3U8g0<#JiUi_k;LT6idQgc#uT2s^m?20X;<sV3A3%W_maf<qi7GP}7@u0I6CAi"
    "C2kfl>V&nBb!6uLa%UKkHL+wIz#r~yzMNQbJTA0{g$WV{sJuJTdsL1!!4?4@fmvj7Rb6Yh(iSTDQXKY+}ZX@OHgEWD`JLy5HnGxcyR>%(x~4=P"
    "(i52}q&+{j_hWbybeKaY<Rm2GU~qO!%z<QZ#sMmyX&%L$}P^KN#=d{Ei4X%=&OluflMhRolS%643wZKXX*Rb#V}m8!zGM76lNhD@ktD%-"
    "KCY>TOEyH=VUyDDCRcU_qZ!%i=`Et1N3RFhVq1YFtbR=yI93{6Owe>OADn`>>OU6<|02IyArras7tscJ>nvRoHe=Z8vUm;!e=K}$t1XLAWNRe&"
    "NnXPU}3I<PBw+P{epYi`@GnX-"
    ";&RpCh~Q3u4Cf~d`elFe;Fqm(_b%7NvPG=n+T3>1xT3o6^HZ>4Y}pN{7&dg3M$Y~J03!!@Ccn0{63S1eni6p`H-"
    "`dwX{%C>DP+h&$1X<c1Hnvs(!O)SQ>7F7&6t27gg=vU>rbYlw?-"
    "arhewyA8>rm`KI$~M1H*=GGs|1n8q+1f`{lF=cezrzFHkMF0ljq3ul7mxWCDtM(XQ522n(p0O?V=K|moFDD`sccmP2op<WvCtC*)IjLk-"
    ";2t2WxYsLwx3uMzM`_dvys!AVtTHoMueD49@JgNQeq;B3RTQZBq0Fw;hdNuRkG!!Rn>QH*NESLb$yN>KxI4Drm`*DH%0A?^@FKw^CJsus$fqOT"
    "!KVC9F$6G!f*LbOm3Q!RE(n4^?Jq{=B8Jj@BEy|cTbux{vCb}u5U`hKye>>o{o_*jC-"
    "`JrbX5@qynoj?#4iizU5Q;=&Gv4E@eM$q63$~R#NV6dQ;hTQ)nnjQfk2Fq20xkMw?sDu9DAP`7!gOZF$ZuDE%JpS!Tms^-"
    "g75Rdt)?BJQ}b1ISgAWvsznK8Fs!yVfYzy8=ZrqZM#j&YMff%5nDpmv?r_jr7V9-HJA#h{iv#13mCMLNBucZ@?S)_HN|K;-4r|nrnw&{KV-YMK"
    ";-"
    "Jpiq@{a@iW&DBHsO0b9*}ecYaUe2TIai|x<qLPPx7TZ$7`LL2uzkv2Em$V6kmV#hl#P_{_8c0c1u3jv^|9(2zcEL#H7#B}IVuGT<<ofKjz>(ue"
    "VP(j&*pdNja3gJ}ZP(v$^8-cQmUx0-N!LLGh?f6h#3=h1#zF_Rmearo(gLJxsRNxq@mDL@j+KS|mms4s~*JSa0i=ua@#ii-kb+M9Op=?(GKy!3"
    "9%AT{^nN;@^zJJzd^k$T;Y^z3?5d<qnbB97GsSyehKxCAXI(^l6g@=3!l&$?3-"
    "DVTiE5+@akhNxwBzf8&Wep&F?5gbQK{43S1$FdLdQoygeUT$n_LCht=sM&QizKAWY0DB5>b$h-"
    "*H9pI#0oC1rPm}|$RQhJwvD^C7*5V`cJSFX+LJD-Xv;fqAo)R%Y{#!iw&l`7SP<Mye1v!A;R8E3%@48{(08C8cOuYHgxoxdgng;Z!?oGr4%Efj"
    "i5!WkfHzxXpcFQQvAF_iYRMEid#%x7n@i=$4c@!I<fJMAKY!o%V7BsU1;|!uB88Cx*@iv04OTs;Ak#0F>DTPSFs+)xc4e+MZRY#6`%)$TPw^es"
    "XoNTPUw~|*OGUX>K(^9bz0t>AF|celuq@bF+L4k(vStF+9knyubw*81d}W1;2_@Po!;4Iec8a#+hyq~%5-"
    "S1+dNNV85%t=+y?|N4Yv)rIp|tRkcx)USWV-"
    "@ny9~1J2HBQJkge`ARj@tBDuw0RraKb>*%tS7G6&~CiN~@|a=Q9hx3Hdv4XWyJV1C_~nS6^YMOKfSW#cKxR(nUzq3>SWeN$)|`#AR^>^rtgakK"
    "~GZ$P$3T*>8L>*-"
    "!=?KwYb5*_qf@5DXHi)?MBydG<K$ReXl1iv*Jm7O;09*&23Mb=QnvFdSZ;nEU?!_3WU8^;LVvjs4kka?7zSdX}#78i<XYhQ2fKiuarNcez0V3}"
    "MwK(>lnlN+07=NP)H>d#PJ9>a&~JKuLMxGvo{g1=BGH6w}6>ci|;eK>hLtnv0mAPYUPH>3sKXp_%KDPo30S4vOr^^u1Tx#d*@y)gs5aSO8TZXZ"
    "vP3K0ZxxrJMQFI9@(4;s7FAgP*#HYjm^R_HZWniynDg@v>`CF%Gwj?+zqP3nIe)64=qxvaZD_^n^+ImmVZvYk#D;b^RVagQy^*#||RtE#Q0L?$"
    "^O1KHg3u{xWJJD~Q!`s5Z=QpO<LWRPtNkZlT(Z8gX?&-"
    "(~q1m;i~CP20dRSzZxFo$ZT8o0iaw$h^}8RpTYbYw?lq)ZcbbL$GS?IorFPZ>4X#{m3-i_2q=#{MIOe|OPljDO`f4^J6-"
    "eF|zXjnLIoMm=&&F%jbR@)~4&$5hAG+<x!Ckg^*gVT;{>SbMr})Tzf82<r?8E4+V>*(7(6H&HOXFx_uKw&}WGiUqNnc(uG=l3ao(eHJOObxFE+"
    "u!hS!qU^KK>-8wDjrL15p5?{ALfL}WrQ}y)uQ<@f+@Ngr3t~W)*ux?nNbVitkzdd<Qe?ZJZ2LDT+Zw-"
    "Ok6&?l<-%1VSrSmYp{3bf1J$rne#Pe~Tcw<_f>ivpz36~SNP{6ryb_1a4z-#aQHCl7Lv7W4q5@F5iFScu!Er-LkTgQPGI`JaH_uVFR62Gukm}>"
    "xzI*RH{sj+4ap~ay9(Uh2C|iLe_bYZrWtw9Rw>2SXH_8^%o*t;2Nk+p4LmiYYD90N0R-"
    "tSY#M1pcoD5y=YF~ejvc&{2yv~muC@TV1ScMQ$3q~d#S-"
    "W?Z_#Sa}2hY=dZR!to>;0%6`M}vGBgKk+D2%gRfwP@~vmJr64UCVXZ>R35*8}b7hWweIpGdu_o-"
    "b?PeeTL14+^dJ0(5{&O%6t}wp|=ic8O+9Wkj_I6bi2UR0k6?h1O)epwiSN@Dhbq3~3FtEqD#6rYj}%Z-"
    "BOCo`JSCfVTFV&^!&$meB1@fm;A=H6^PMkPWoOOVRvP`}(dgKwHy;U?u>x?VjnC-"
    "&aVen@^aA4i(2h+d^R#sBM$0R5hkG+&Wb^n$euxxI5`5DL`#y64zO-lhGXtQVg|KY%ZZncXy`6o71=Vv=bTXeF!JjE(=<B!0iZXdl+gveM;i)R"
    "@t+UNc(Egsk>2&qIQ*G?BeF7fZFyWoR6K<;TJ5%Q5mowP+KkeR<6I-"
    "z=$bs2me&RB5etRXHapYIZnS7>eqTj+Uko8zeXuhooEdlEveM*W;#50lrmLnRezIvAZ-"
    "i(M~+N+sA^~;pX>8@inOhgOENZa<VokABV{}x=4?Ik8W)3C4CD6qoQ1M0U~we_s)c-"
    "QnqkqiLmw5AU>i_oSUj)nXM^Ob%ljN@JKG)7){_E=I|*m90mXX6Dml9op_!xY4UDRYIx)3V1J+oGUH0Q2?K<%*&_u;jIlW1$!%NNKO%bGeJ;t%"
    "(TLsv<N-CcmU<|YQ@ScWMuH5gs>-<LA7VtI96xBSuX0tY6h{Z@-J+JTS991>awty4%+wFBOkhX^Bkv3NvoSP%F-"
    "EJC7dJK3e5tRIgOGHp*e5408%y&rJe&5Wj>^OTHHRxF10j8`_2>?@8cwR{&lLl8r=+4aCBSG_xS3-rFq$E=##?z%8ydRHy^G|n{*6G-"
    "4K+e)0x>h4Wt94Ig!jj2aboy&i)nisGP2v9#AgjRv@RU_Cvdc6U4_@4gEXInAk*<CD(D!WFf?u7eQaHn1LfI*tk$;7>o#leG9d06GWtIq807pU"
    "bwEd}`gH^b~bh6@}wKYQgA3LUHUoa35QSLFC;dl%C2<--U`i)Og$p8}*HSM_3yPJ}*-"
    "*g8fBbt61uVIZAp@A(tk9*{#r%2m<E@z_cw&&jCHj{wb7f)gq@-?JT_4IS1t+W(DwB6fu?cP_R4|`YZce<-"
    "coBAuF?f;wM+dO>TTQ=LX;k!#TV#+Ay)g>Cd;s0Pbe>_goT&g@pZwXjfQ%m7K+94><J}26)83}fQ&-"
    "UP1Gr$p<Ljg@Rc8>fjo^522wIh?FB}@+$ZKy5PuC-CTOMq(9n|)*X9kYMOPDP61ApTy9Js^W}BVI12xBu_6LC;$hE%k|G{EBBg>*bf*4SHGSg@"
    "r`TG_y|P8M}=g%W6R`=GiJ*UN3pJ;+zGDb^KWiz1wr1ZNKttw@OcgKw+A?ni1)+H@86NF!7~mItlMlwjCg~lH+}aN~?nvaK6nvTluSnvk`f7>}"
    "(w8(EONjLv<p-HYIHs*x8F+3A#$i%6EwTyYXHiSckn{I~I(NE+pfCJ>T4Yi+&K^S{RjdC!u)!rd;zMw;Qd?&v-"
    ")Cs6?s~WRi;E!kZ(<6()HiDJA0^d2BIIwiNOpWKwCPD`BGo4OtkJcV@0iku(qYxSC-P?Vx-"
    "EgZ_?Zd&WX$&w0gjUjJdv>oMn*nDg!}4j;*)XNva-ig&%K3zZ;?&X``#WYOw^$G8P%_xVjm(UyL*2YKD5E1t&k<<wmit3h6`ZfU9!ZdNNTJeQ7"
    "d=F;(HE*&wKc83BwiKjf<%N>gk=8Aw+ejqA+NzSIrsZE3uW!iM828s*t!Lc?lnstjh_EvaqA`G$T0u48+y{;qf@qZ;ial;>}_;vc%z%!=01znF"
    "V`M7mIFJT->WVDeA0kwL*;Mtxj3Tni9PyCH|wtEo5vn|219bb61=TVpboiezrQz(O{D1(0;b?ZwR{P<-"
    "V{BRjuqi(%LJ#)8$wF|nW7}&{hJD08kT+&jszDE5UL9DY8uEDmeVMlE-+?s`1$*9p5K+8-"
    "0TQ_C1{Txe9^~Z7&PkFZ2;Rc&H%nyXBfM;9HvrU0dmeodVtab*8W2LgC`Yikq-KYXj+IyFm-"
    "T+(C9t1%7X25L(4j+omZG&761FIOzN?UF6W~PCxvRMfm>SAA|&gSJ6&$fK2mUY)yv{#ZEcve?^j|bH>imee@_Iw+|cOR`5^@te;rnfrc?50>Xp"
    "+>#f79!;@1lLmZB9GKeD~t6M;bM<)F$lZhY-`|bfj3)ptv36wqH7#fXV{R87-"
    "Koc*orZ>T=mgTni|Nhmf3QeDm@J?$^!u!mY9Dd*j8TlFoJw|%FcFMy%Yh<Yn*LWK%qdXrNG%bnBT&yU*T-"
    "e?eNN&e`;dcTj5DcKbR?EHdMZ}7X3`iXoyPAH`VpdE>^ZAXUHu8sF!6~Z$!RU4NK6f9*SL0akhC<XAFp`yZ{nNd(6s}0mo2dhUr!3hl5Qud<fa"
    "ysZe^z<sZFU33ZVi0&bzmcn!3rkuxx=Nl3~;t7Pgc;2L!L_^zS#6-"
    "zF<fR;HE!$4b(mY>v54gk9PkC~x6gKfV#@~}|3p8Ruaoi1)SXIq)C3;_!@5nC<?O~Z`<D{f1kJh#Rs|8a>oGqmg^xv7D+J3dx9=>s{Tyo@CJQ9"
    "YrN*+n_6pBFT=fVMfZQG^Ex+<k-z*3e}8jOq1M!-"
    "axY5~;axz2E;N0q1j|?Y>#UYFmM`NxyETJvcj6>8QtAMB~O?W$q5<6vxpzRu)GtOWNos6N&WckcY|{3UmhA_H!$3vG}x*mTqpPRlA-"
    "<RKwpfi@T=SVz?nRtHLo{I|9Hg7vPp(0d2XVcN_O9vV?n8xA8@*-"
    "YDeZje@e|I3^z6D8LU6^ID4B)f)vs1QICR;G1{mk;b*%uk!+En^92h84aX;`k3>A80@m5m-XDjv*kI_)-"
    "%k7Xshk&Mk?&h+}8ba`~%T8MGK;|%*Jb<8gbAoqOH2D=my=Nk=fs7F|d6O#}7nX4UlT^!1>P8@&VCyYhRRnR(`vjU2x?srm~oBf$B}0O5b!`0D"
    "7Qj2;fo=Pt^VQCop_J5pDORc_rGW^_*xsZDgjo2cqpZL933Lo)c}|Sn(-"
    "^jES}fL|b?bopz8<#HywN<uRieXX(61T5|so<*%kQ!$<|(YGO$bFoa5|_#ZBuhSAq!C+~*vT_5|{EA{G^t`J33Ih~n|J%G0L%2P@<2=c$BMCu?"
    "f%O0#rMS&ADq<Wha8o75g`^L3hX*&aLb-"
    "#ZWXkAPysBu^isctE4f#YSCb%(O?^pHt#GrYGwi~~<$wo4;HI5Mg`yS(``UJz}AI5Dm*7ZMIgK+q7H?3nCijH_w`TiW+A>m`%1Vc>Qc7pi3knw"
    "F#os%08S+%)fwuq!Qrr^<n+(*J8!&TxDzEZ7YdNiMkvv$89F{j-"
    "K(FwWRS+vy!48^j0$5u}B{TZu%eJd!!wL_@{<PD13vnTXu%bxz+xQ8P$(dm7<lY$BI8r+N*W$o)6dQ~QJB<3C>{DeL2gJ?vIsL-"
    "~XO>UhI$2v)IHYt{gU_B*1j&eelcuhUkk1fNA!^Bz&B3AO$WR{RFeC`#3s;kGrK_!g7xqa+k~s$$yx-A4L8DH%bSE`&=HDN0-"
    "W#6KGPyF%+9a>yGifuE4J(TOzz3!Jf>2g#pNF0P$-"
    "+*2N+p2_nXRODG;Cj}kTY&7T<8k9BcG<j4{I=myXllD?9Y1TMrbhy8FF&Q7rsf5=88lgx1h5-Do!0Mi^NL!6iH;t9yRIc8dG{<qh;N-"
    "<9TH%z%pD-c;NObdtb(}ncQ;_9-"
    "b;ixrF&V(SC2kC##4nJx<vyj9ZB`>xkw@ry7@;{LX*aHDPm)aA<K6C&wlk2nGmy5E*H`<e`~F7<9e14lQQ~`L6N~5@5PP|xp*-"
    "+Zg<Uz(AS=(JHZN&UboW#ha#ZS8mer2(?k2cL+Cqh|X1Gy?b*n*@yo|JB4Tf9gqbcPg6iUX5L8tR+@96$yAV7JJwN0uC?F7({f_CA02MBxNXlP"
    "}MO$D_d6z0QORlb_DtJ4Ycv8)X*<`HU-sH$w2=0_<xQ3qD$_4=5SUt(=r51tu$r^dGaeOkoy-"
    "aRzmW4ON0Es{R5Fv+n*6?okVeQ_rsIyxK09VnQ9S$w*422pY3Co3J38w&PE%{?H|C(qyCw<VZoA+y3XsK$Le;=UC-Wca?_ecd6g47|qyx9)v<Y"
    "TIPn`gu)#UF?qNCsdD<+By}jYPh%Q8x^6GlgEE|qxQH_XWXbW2Dbl?{S|pCCx{YJHRth^Y<pKjko^X$EGzH$vhsFA(qPHQq-QiRq#~~s%WH*(e"
    "6uCvUMmP>gn^5oikl(PuK)`(Anxv=P8@sH?6GRL%c}W;ZmV3oN|j@a?zg->Df<T9cIm%&^3-"
    "(O?tBO>sbPjK(uryT(W~i1q7sLGessI@4c(AxYnbk%;8?M#c40_i8tQBPJ-dr|UhnU|i}n_u|D0}H&o|DF&xmn!<Dd%Lnja0@CAOgju$#8CMRa"
    ">wHV8;_MWq7rP7PLxR&8Geje}#9FS$!c)~@W^UfpM@u%B<~bSjVWJl|5iD%hh<eg)b?9Uk+%ZirDG1CVZ2F*=^t`|I_5o<IL7-"
    "IjJ44@&V@mP7v%ccD6e@sig@wp={5bn*JP_1#;#?SgJQ-_BGhckR20ZV1Vz6ozsj?#8B3U_}mf(B-"
    "Q=QbG^c3>w=%3U%>Hqsliasw>@ArS+iOZh_I%PJh>-FqB)aJ87(I$FGW6Y!7nvb^&4@Vxta-"
    "8|CM+RSA|;H1BG2S7}wO2*^;ihMF{62iYxd=gtk<ZSy+mr0>MzS(_i-xgygk!k|&o4$nxafJ7!nJc`O5$ITKeT9>QcmE}r`(LC?u7E#lOYIms!"
    "YY;`IGfG!VA?Y2p2Wf7lbl>}ULAPZxGwCt?`M;XPMoePQLjRv9u`hJn<)VmdY1BlXg-"
    "r@D`s=XCHIWu>jZH&BVUj2bX$IZ)RoK*>;KUVj@fxMUF^h5(K3s|O`@gTpI$XQy=^3$w@`-y3Rb%^5WBU-"
    "1QFk2<oDu8Z*X=`(9PWAh(0{DM{nx`Zdp}lwvDFOFG%bw}Tg??)&An%*AtFaA{J2ep7ZfE@rxP*Oh?FBWo>9v@-"
    "74?;z6R0z)(>3iwzq8*{TKVy00OoigSNz=&Hu)JHNOR#{$V$8L$^IHblYMBv%lH#-"
    "0aX46%pxae+>8L8tJWXBE7%dq3ykxqr84YxBcJVYCVbIE*0e#Bl-1K>xOQ7oQd8lH!_aZh3p(E1Paq_ukL947A-dUHBu(4nr>Tz(p*hx-"
    "o;zlY4|&$vF+S}gl<xq!EDUVhxPa@7|sK_X_z>FJL}!jZ4<Lz_N>Pqocx5+`qETomCOW^qZ;?2_98UZ$s1E8rm86(`<<rfwv}QN#+oyL&xJ&m8"
    "<d-miTBNhq_Zf4K+_5lc-uswLk$VKlhx}_-D^^O5OO6PtMoG_-?o}smATxHA0=CWz;ui0qc;!WjF@IORw~7UQeunP3T7=t#VQ|m$?v8C$wbD-"
    "O}ep|ezDxP$Q`6!k>-33t<MAWQaCv$E_pfZyCaH4lZIYZSpC>-ay)`E?n2AExt#CoN49Nyb8m;}ZL$+}SxPPeipcAVahif{8~0mwz^-"
    "Gv2Q1>L?szKIU$JeY&5rOzqlJ=RW~uQce|WiAfsjpskX0Y5si@OYx+PPwW(6%b9hWz<nR~UF`w<Ph^WvoRBilAhTv<n;L<dz6trmG2P(aDAm~A"
    "UTJh?#Eq&U>%pxIjz&h8?}{__*M5Ud}{w<W(Dx@|(PJ%et$Ot+l_M{K-"
    "ai7>LOc)EN$93(1hKI8=Vv8u=F8q$f<$J2sutBF1HmSj%U4`tk<*QLX5HmLkpAQh`6r8s<N6K<6UnDM1{u}=TSs)R7ND2{<9K9HLramP>ei0Hw"
    "haUE-"
    "C0GUK{t%&uy!kZ98_4O&?)}nS*xaJl8IwWtCI$%<@(#nD0M*YT8UlV1)@^;mV#=pe#@I|Mwjzt$N=Rm)9fFS$*&boQstVr>j3AdQ4WVB+CE~Pm"
    "?T()yNVT_uUO}GUTk6aCZ(pQArd?wsVuA}OsLB0*VOICNnJR@{#oIt|I9rTfU1axKTH5`6ES9dWf<zEHzT^CD|Jo{_HE#do~tWN~iZL2s-"
    "@aFdfvbzbiA(DzS^;d}7o&s@81{lPx$)6~ZfD(%gYDB4cwo*)-"
    "aO=!Q`r^{5Qv5X3tzfzeedj|~2#55O5iyC;B5x~IYOy{np8Z8p9n(!AgWWKi!68Q<;mp8hB_nPXJ{6aNjJS1i&xl(UH!V0}M=reDa>(4Z&s#{n"
    "nSXTK7>U!MUmI~duZUalImNHR|J*AT%GBK1RCm*Klnj@GgU^3Q6QT(=b8fE*x3%98Zue&RHQ_d2Ynmq9CO%G+%XD$dUJ7cXh4R{2S-"
    "4uzcsiwM18(yba697bLoaG3?JKm#K&1l9?OG&N?__9KeqKtAnthZF*q2~mZ3AxIF>Ao>GT>Gjp%tQTUDeDLA{^>UQKW3ZZSttF|7vn*sL+%CQd"
    "gQauqbWUm@xD?c(-"
    "~mQk7Szip@M9HG|ab6Jb~@HMC4k3&8Dq4Y)M|`42jtNgs;}mN`mES_;?_W~+e$*NSn00;gimbxmH4Xwe70;FO5=7j!^F+o|UC)244{LXPzwD%z"
    "+&w>iI{d>wq-DlU;iQfJ+i#mHJTP~8@XmbK8Wtz(zBH6zJB(`t+?FocGO?$U0>lE_B|2pxCJCp-kjaI2fPr=f!jDgCXVbV$oQqk)M0CEvE0gq7"
    "QjMI;(<4>tlAr69u%gGS-t8_{P8i^jBLj@5`L<>ZVNggry^ain(O+bW9{E;jq|N4{;~m*Cqz;FrGeZO6L2exp$zUjNTO|NJ*lg}lE"
)

_ATLAS_FILE = Path(__file__).parent / "glyphs.json"
ATLAS = json.loads(_ATLAS_FILE.read_bytes() if _ATLAS_FILE.exists() else zlib.decompress(base64.b85decode(_GLYPHS_Z85)))

BG, TEXT, MUTED, DIM = "#05060F", "#F4EDFE", "#A8A4B3", "#6E6A7C"
BLUE, PINK = "#63BAFD", "#FF41C8"
LEVELS = ["#151A2E", "#1D3366", "#3164C4", "#63BAFD", "#FF41C8"]
LEVEL_NAMES = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
UA = {"User-Agent": f"{USER}-profile-activity"}


# --------------------------------------------------------------- data
def fetch_graphql(token: str) -> tuple[list[dict], int]:
    query = """
    query($login: String!) {
      user(login: $login) {
        repositories(ownerAffiliations: OWNER, privacy: PUBLIC) { totalCount }
        contributionsCollection {
          contributionCalendar {
            weeks { contributionDays { date contributionCount contributionLevel } }
          }
        }
      }
    }"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": USER}}).encode(),
        headers={**UA, "Authorization": f"bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if "errors" in payload:
        raise RuntimeError(payload["errors"])
    user = payload["data"]["user"]
    days = [{"date": d["date"], "count": d["contributionCount"], "level": LEVEL_NAMES[d["contributionLevel"]]}
            for w in user["contributionsCollection"]["contributionCalendar"]["weeks"]
            for d in w["contributionDays"]]
    return days, user["repositories"]["totalCount"]


def fetch_public() -> tuple[list[dict], int]:
    req = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers=UA)
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
    counts = {}
    for m in re.finditer(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
        c = re.match(r"\s*(\d+) contribution", m.group(2))
        counts[m.group(1)] = int(c.group(1)) if c else 0
    days = []
    for m in re.finditer(r"<td[^>]*>", html):
        tag = m.group(0)
        date, level, cid = (re.search(p, tag) for p in (r'data-date="([^"]+)"', r'data-level="(\d)"', r'id="([^"]+)"'))
        if date and level and cid:
            days.append({"date": date.group(1), "count": counts.get(cid.group(1), 0), "level": int(level.group(1))})
    days.sort(key=lambda d: d["date"])
    req = urllib.request.Request(f"https://api.github.com/users/{USER}", headers=UA)
    repos = json.load(urllib.request.urlopen(req, timeout=30))["public_repos"]
    return days, repos


def stats(days: list[dict]) -> dict:
    total = sum(d["count"] for d in days)
    active = sum(1 for d in days if d["count"] > 0)
    longest = run = 0
    for d in days:
        run = run + 1 if d["count"] > 0 else 0
        longest = max(longest, run)
    current = 0
    seq = list(reversed(days))
    if seq and seq[0]["count"] == 0:  # today not over yet: the streak is still alive
        seq = seq[1:]
    for d in seq:
        if d["count"] == 0:
            break
        current += 1
    return {"total": total, "active": active, "longest": longest, "current": current}


# ------------------------------------------------------------ drawing
class Text:
    """Outlined text from the prebuilt glyph atlas (fonts match the hero banner)."""

    def __init__(self):
        self.defs: dict[tuple, str] = {}

    def width(self, font: str, s: str, size: float, tracking: float = 0) -> float:
        f = ATLAS[font]
        adv = sum(f["glyphs"].get(ch, f["glyphs"][" "])["adv"] for ch in s)
        return adv * size / f["upem"] + tracking * max(len(s) - 1, 0)

    def __call__(self, font: str, s: str, size: float, x: float, y: float, fill: str,
                 anchor: str = "start", tracking: float = 0) -> str:
        f = ATLAS[font]
        k = size / f["upem"]
        w = self.width(font, s, size, tracking)
        x -= w / 2 if anchor == "middle" else w if anchor == "end" else 0
        uses = []
        for ch in s:
            g = f["glyphs"].get(ch, f["glyphs"][" "])
            if g["d"]:
                key = (font, size, ch)
                if key not in self.defs:
                    self.defs[key] = (f'<path id="g{len(self.defs)}" transform="scale({k:.5f} -{k:.5f})" '
                                      f'd="{g["d"]}"/>')
                gid = self.defs[key].split('"')[1]
                uses.append(f'<use href="#{gid}" x="{x:.1f}" y="{y:.1f}"/>')
            x += g["adv"] * k + tracking
        return f'<g fill="{fill}">{"".join(uses)}</g>'


def render(days: list[dict], repos: int) -> str:
    W, H = 1200, 404
    T = Text()
    s = stats(days)
    last = dt.date.fromisoformat(days[-1]["date"])
    parts = []

    parts.append(f'<circle cx="44" cy="47.5" r="3.5" fill="{BLUE}"/>')
    parts.append(T("mono_med", "PUBLIC ACTIVITY", 13, 58, 52, TEXT, tracking=2.2))
    parts.append(T("mono", f"last 12 months · updated {last.day} {last.strftime('%b %Y')}", 13, W - 40, 52,
                   DIM, anchor="end"))

    plural = lambda v, word: f"{word}" if v == 1 else f"{word}s"
    cols = [(f"{s['total']:,}", "", "Contributions"),
            (str(s["active"]), "", "Active days"),
            (str(s["current"]), plural(s["current"], " day"), "Current streak"),
            (str(s["longest"]), plural(s["longest"], " day"), "Longest streak"),
            (str(repos), "", "Public repos")]
    cw = (W - 80) / len(cols)
    for i, (num, unit, label) in enumerate(cols):
        x = 40 + i * cw + (0 if i == 0 else 28)
        if i:
            parts.append(f'<path d="M{40 + i * cw:.1f} 86V154" stroke="#FFFFFF" stroke-opacity=".08"/>')
        parts.append(T("display", num, 46, x - 2, 128, TEXT))
        if unit:
            parts.append(T("body", unit, 18, x + T.width("display", num, 46) + 2, 128, MUTED))
        parts.append(T("body", label, 15, x, 152, MUTED))

    # heatmap: one column per week, Sunday on top (GitHub's layout)
    pitch, cell = 20, 15
    first = dt.date.fromisoformat(days[0]["date"])
    start = first - dt.timedelta(days=(first.weekday() + 1) % 7)
    weeks = ((last - start).days // 7) + 1
    gx = W - 40 - (weeks * pitch - (pitch - cell))
    gy = 214
    for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        parts.append(T("mono", name, 11, 40, gy + row * pitch + 11, DIM))
    last_label_col = -9
    cells = []
    for d in days:
        date = dt.date.fromisoformat(d["date"])
        col, row = (date - start).days // 7, (date.weekday() + 1) % 7
        x, y = gx + col * pitch, gy + row * pitch
        if date.day == 1 and col - last_label_col >= 3:
            parts.append(T("mono", date.strftime("%b"), 11, gx + col * pitch, gy - 10, DIM))
            last_label_col = col
        extra = ' stroke="#FFFFFF" stroke-width="1.5"' if date == last else ""
        cells.append(f'<use href="#c{d["level"]}" x="{x}" y="{y}"{extra}/>')
    parts.append("".join(f'<rect id="c{i}" width="{cell}" height="{cell}" rx="3.5" fill="{c}"/>'
                          for i, c in enumerate(LEVELS)).join(['<defs>', '</defs>']) + "".join(cells))

    fy = H - 24
    parts.append(T("mono", "generated from GitHub's API by a daily GitHub Action", 12, 40, fy, DIM))
    lx = W - 40 - 36 - (5 * 18 - 4)
    parts.append(T("mono", "less", 12, lx - 8, fy, DIM, anchor="end"))
    for i, c in enumerate(LEVELS):
        parts.append(f'<rect x="{lx + i * 18}" y="{fy - 11}" width="14" height="14" rx="3" fill="{c}"/>')
    parts.append(T("mono", "more", 12, W - 40, fy, DIM, anchor="end"))
    parts.insert(0, f'<defs>{"".join(T.defs.values())}'
                    f'<linearGradient id="edge" x1="0" y1="0" x2="{W}" y2="{H}" gradientUnits="userSpaceOnUse">'
                    f'<stop stop-color="{BLUE}" stop-opacity=".45"/><stop offset=".5" stop-color="#FFFFFF" stop-opacity=".06"/>'
                    f'<stop offset="1" stop-color="{PINK}" stop-opacity=".4"/></linearGradient></defs>'
                    f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="26" fill="{BG}" stroke="url(#edge)"/>')
    title = (f"GitHub activity for {USER}: {s['total']} contributions and {s['active']} active days in the last "
             f"12 months, current streak {s['current']}, longest streak {s['longest']}, {repos} public repos")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none" '
            f'role="img" aria-label="{title}"><title>{title}</title>{"".join(parts)}</svg>')


def main() -> int:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    try:
        days, repos = fetch_graphql(token) if token else fetch_public()
    except Exception as exc:  # API hiccup: fall back to the public calendar
        print(f"GraphQL failed ({exc}); using the public calendar.", file=sys.stderr)
        days, repos = fetch_public()
    if not days:
        print("No contribution data returned; leaving the existing card untouched.", file=sys.stderr)
        return 1
    svg = render(days, repos)
    OUT.write_text(svg, encoding="utf-8")
    s = stats(days)
    print(f"{OUT.name}: {s} repos={repos} ({len(svg.encode()) / 1024:.1f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
