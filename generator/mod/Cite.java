package archipel;

import java.io.BufferedInputStream;
import java.io.DataInputStream;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.IntTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.entity.StructureBlockEntity;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructurePlaceSettings;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;

/** Pose les tranches de chantier de ville/<ville><étape>.bin (écrit par generator/pack.py), comme le ferait « place template ». */
public class Cite {
    record Morceau(BlockPos pos, CompoundTag tag) {}

    static String lu = "";
    static List<List<Morceau>> tranches;

    static int varint(DataInputStream in) throws IOException {
        int v = 0, d = 0, b;
        do { b = in.readUnsignedByte(); v |= (b & 127) << d; d += 7; } while (b > 127);
        return v;
    }

    static CompoundTag etat(String s) {
        CompoundTag t = new CompoundTag();
        int i = s.indexOf('[');
        t.putString("Name", i < 0 ? s : s.substring(0, i));
        if (i > 0) {
            CompoundTag p = new CompoundTag();
            for (String kv : s.substring(i + 1, s.length() - 1).split(",")) { String[] q = kv.split("="); p.putString(q[0], q[1]); }
            t.put("Properties", p);
        }
        return t;
    }

    static ListTag entiers(int... v) { ListTag l = new ListTag(); for (int i : v) l.add(IntTag.valueOf(i)); return l; }

    static void lire(String nom) throws IOException {
        List<List<Morceau>> l = new ArrayList<>();
        try (DataInputStream in = new DataInputStream(new BufferedInputStream(Cite.class.getResourceAsStream("/ville/" + nom + ".bin")))) {
            CompoundTag[] pal = new CompoundTag[in.readUnsignedShort()];
            for (int i = 0; i < pal.length; i++) pal[i] = etat(in.readUTF());
            for (int n = in.readUnsignedShort(); n > 0; n--) {
                List<Morceau> tr = new ArrayList<>();
                for (int m = in.readUnsignedShort(); m > 0; m--) {
                    BlockPos p = new BlockPos(in.readShort(), in.readShort(), in.readShort());
                    int sx = in.readShort(), sy = in.readShort(), sz = in.readShort(), c = varint(in), k = -1;
                    int[] ou = new int[c];
                    for (int i = 0; i < c; i++) ou[i] = k += varint(in) + 1;
                    ListTag blocs = new ListTag(), palette = new ListTag();
                    int[] place = new int[pal.length];
                    for (int i = 0; i < c; i++) {
                        int b = varint(in);
                        if (place[b] == 0) { palette.add(pal[b]); place[b] = palette.size(); }
                        CompoundTag t = new CompoundTag();
                        t.putInt("state", place[b] - 1);
                        t.put("pos", entiers(ou[i] / sz % sx, ou[i] / sz / sx, ou[i] % sz));
                        blocs.add(t);
                    }
                    CompoundTag t = new CompoundTag();
                    t.put("size", entiers(sx, sy, sz));
                    t.put("palette", palette);
                    t.put("blocks", blocs);
                    t.put("entities", new ListTag());
                    tr.add(new Morceau(p, t));
                }
                l.add(tr);
            }
        }
        tranches = l;
        lu = nom;
    }

    static int batir(ServerLevel w, String nom, int tranche) {
        try { if (!nom.equals(lu)) lire(nom); } catch (IOException e) { throw new RuntimeException(e); }
        for (Morceau m : tranches.get(tranche)) {
            StructureTemplate t = new StructureTemplate();
            t.load(BuiltInRegistries.BLOCK.asLookup(), m.tag);
            t.placeInWorld(w, m.pos, m.pos, new StructurePlaceSettings(), StructureBlockEntity.createRandom(0), 2);
        }
        int n = tranches.get(tranche).size();
        if (tranche == tranches.size() - 1) { tranches = null; lu = ""; }
        return n;
    }
}
