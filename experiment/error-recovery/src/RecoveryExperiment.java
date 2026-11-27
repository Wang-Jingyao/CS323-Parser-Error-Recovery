import generated.*;
import org.antlr.v4.runtime.*;
import org.antlr.v4.runtime.tree.*;
import org.antlr.v4.runtime.misc.ParseCancellationException;
import java.nio.file.*;
import java.util.*;
public class RecoveryExperiment {
 static String csv(Object... xs){List<String> s=new ArrayList<>();for(Object x:xs)s.add("\""+String.valueOf(x).replace("\"","\"\"")+"\"");return String.join(",",s);}
 static boolean clean(ParseTree t){if(t instanceof ErrorNode)return false;if(t instanceof ParserRuleContext && ((ParserRuleContext)t).exception!=null)return false;for(int i=0;i<t.getChildCount();i++)if(!clean(t.getChild(i)))return false;return true;}
 static boolean sentinel(ParseTree t){if(t instanceof Splc.FunctionDefContext){Splc.FunctionDefContext f=(Splc.FunctionDefContext)t;if(f.Identifier().getText().equals("sentinel") && f.getText().equals("intsentinel(){return777;}") && clean(f))return true;}for(int i=0;i<t.getChildCount();i++)if(sentinel(t.getChild(i)))return true;return false;}
 public static void main(String[] a)throws Exception{
 String id=a[0],cat=a[1],strategy=a[2],out=a[4];List<String> diags=new ArrayList<>();int[] counts={0,0};
 SplLexer lexer=new SplLexer(CharStreams.fromPath(Path.of(a[3])));lexer.removeErrorListeners();
 lexer.addErrorListener(listener(id,strategy,"lexer",0,counts,diags));CommonTokenStream tokens=new CommonTokenStream(lexer);tokens.fill();tokens.seek(0);
 Splc parser=new Splc(tokens);parser.removeErrorListeners();parser.addErrorListener(listener(id,strategy,"parser",1,counts,diags));parser.setErrorHandler(strategy.equals("default")?new DefaultErrorStrategy():new BailErrorStrategy());
 final ParserRuleContext[] root={null};parser.addParseListener(new ParseTreeListener(){public void visitTerminal(TerminalNode n){}public void visitErrorNode(ErrorNode n){}public void enterEveryRule(ParserRuleContext c){if(root[0]==null)root[0]=c;}public void exitEveryRule(ParserRuleContext c){}});
 boolean returned=false,aborted=false;String exception="",note="";
 try{parser.program();returned=true;}catch(ParseCancellationException e){aborted=true;exception=e.getClass().getSimpleName();note="Cancellation at line "+parser.getCurrentToken().getLine()+", column "+parser.getCurrentToken().getCharPositionInLine();}catch(RuntimeException e){exception=e.getClass().getName();note=e.toString();}
 String tree=out+"/examples/"+id+"_"+strategy+".tree.txt";Files.writeString(Path.of(tree),root[0]==null?"NO TREE":root[0].toStringTree(parser));
 Files.write(Path.of(out,"diagnostics.csv"),diags,StandardOpenOption.CREATE,StandardOpenOption.APPEND);
 System.out.println(csv(id,cat,strategy,returned,aborted,tokens.LA(1)==Token.EOF,counts[0],counts[1],root[0]!=null&&sentinel(root[0]),tree,exception,note));
 }
 static BaseErrorListener listener(String id,String strategy,String source,int index,int[] counts,List<String> ds){return new BaseErrorListener(){public void syntaxError(Recognizer<?,?> r,Object o,int line,int column,String msg,RecognitionException e){counts[index]++;ds.add(csv(id,strategy,source,line,column,msg));}};}
}
