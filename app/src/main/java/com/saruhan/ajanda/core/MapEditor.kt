package com.saruhan.ajanda.core

import kotlin.math.abs

data class NodeSize(val width: Float, val height: Float)

/** A visible node with its absolute centre and size. */
data class PlacedNode(val node: MapNode, val x: Float, val y: Float, val size: NodeSize, val childCount: Int) {
    val left get() = x - size.width / 2
    val right get() = x + size.width / 2
    val top get() = y - size.height / 2
    val bottom get() = y + size.height / 2
    fun contains(px: Float, py: Float, slop: Float = 0f) =
        px in (left - slop)..(right + slop) && py in (top - slop)..(bottom + slop)
}

const val BRANCH_COLORS = 8

/** The x of an imported branch that has a side but no place yet; the editor lays such maps out on opening. */
const val UNPLACED = 1f
private const val GAP_X = 72f
private const val GAP_Y = 18f

/** Edits one mind map in memory, with undo. Nodes are immutable, so a history entry is just a list. */
class MapEditor(initial: List<MapNode>, private val sizeOf: (MapNode) -> NodeSize) {
    var nodes: List<MapNode> =
        if (initial.any { it.parentId != null && abs(it.x) == UNPLACED && it.y == 0f }) tidied(initial) else initial
        private set
    private val undoStack = ArrayDeque<List<MapNode>>()
    private val redoStack = ArrayDeque<List<MapNode>>()
    val canUndo get() = undoStack.isNotEmpty()
    val canRedo get() = redoStack.isNotEmpty()

    val root: MapNode get() = nodes.first { it.parentId == null }
    fun node(id: String): MapNode? = nodes.find { it.id == id }

    private fun commit(next: List<MapNode>) {
        if (next == nodes) return
        undoStack.addLast(nodes)
        if (undoStack.size > 100) undoStack.removeFirst()
        redoStack.clear()
        nodes = next
    }

    private fun edit(id: String, change: (MapNode) -> MapNode) = commit(nodes.map { if (it.id == id) change(it) else it })

    fun undo() {
        redoStack.addLast(nodes.takeIf { canUndo } ?: return)
        nodes = undoStack.removeLast()
    }

    fun redo() {
        undoStack.addLast(nodes.takeIf { canRedo } ?: return)
        nodes = redoStack.removeLast()
    }

    /** Visible nodes, parents before children. */
    fun placed(): List<PlacedNode> {
        val children = childrenByParent()
        val out = ArrayList<PlacedNode>(nodes.size)
        fun visit(node: MapNode, px: Float, py: Float) {
            val kids = children[node.id].orEmpty()
            val x = px + node.x
            val y = py + node.y
            out += PlacedNode(node, x, y, sizeOf(node), kids.size)
            if (!node.collapsed) kids.forEach { visit(it, x, y) }
        }
        visit(root, 0f, 0f)
        return out
    }

    private fun childrenByParent() =
        nodes.filter { it.parentId != null }.sortedBy { it.position }.groupBy { it.parentId }

    fun addChild(parentId: String, text: String = ""): String {
        val parent = nodes.first { it.id == parentId }
        val siblings = nodes.filter { it.parentId == parentId }
        val isRoot = parent.parentId == null
        val side = if (isRoot) {
            if (siblings.count { it.x >= 0 } <= siblings.count { it.x < 0 }) 1f else -1f
        } else if (sideOf(parent) < 0) -1f else 1f

        val open = parent.copy(collapsed = false)
        val color = if (isRoot) siblings.size % BRANCH_COLORS else parent.color
        val draft = MapNode(
            mapId = parent.mapId, parentId = parentId, text = text, color = color,
            position = (siblings.maxOfOrNull { it.position } ?: -1) + 1,
        )
        val size = sizeOf(draft)
        val before = nodes
        nodes = nodes.map { if (it.id == parentId) open else it }
        val placed = placed()
        nodes = before
        val at = placed.first { it.node.id == parentId }
        val dx = side * (at.size.width / 2 + GAP_X + size.width / 2)
        val sameSide = placed.filter { it.node.parentId == parentId && it.node.x * side > 0 }
        val startY = sameSide.maxOfOrNull { it.bottom + GAP_Y + size.height / 2 } ?: at.y
        val y = freeY(placed, at.x + dx, startY, size)
        commit(keepingLayout(nodes) { list -> list.map { if (it.id == parentId) open else it } + draft.copy(x = dx, y = y - at.y) })
        return draft.id
    }

    fun addSibling(id: String, text: String = ""): String = addChild(node(id)?.parentId ?: id, text)

    private fun sideOf(node: MapNode): Float {
        var top = node
        while (true) {
            val parent = node(top.parentId ?: return top.x) ?: return top.x
            if (parent.parentId == null) return top.x
            top = parent
        }
    }

    /** First y at or below [startY] where a node of [size] centred on [x] touches nothing. */
    private fun freeY(placed: List<PlacedNode>, x: Float, startY: Float, size: NodeSize): Float {
        var y = startY
        while (true) {
            val hit = placed.filter {
                abs(it.x - x) < (it.size.width + size.width) / 2 + 8 &&
                    abs(it.y - y) < (it.size.height + size.height) / 2 + GAP_Y - 1
            }.maxByOrNull { it.bottom } ?: return y
            y = hit.bottom + GAP_Y + size.height / 2
        }
    }

    /**
     * Renames a node, growing it away from its parent so that it does not cover the parent or its children.
     * With [amend] the rename joins the previous step, so adding and naming a branch undo together.
     */
    fun setText(id: String, text: String, amend: Boolean = false) {
        val old = node(id) ?: return
        val new = old.copy(text = text)
        val from = sizeOf(old)
        val to = sizeOf(new)
        val dx = (to.width - from.width) / 2
        val side = if (old.parentId == null) 0f else if (old.x < 0) -1f else 1f
        val next = keepingLayout(nodes) { list -> list.map {
            when {
                it.id == id -> new.copy(x = new.x + side * dx, y = if (amend) new.y + (to.height - from.height) / 2 else new.y)
                it.parentId == id -> it.copy(x = it.x + if (it.x < 0) -dx else dx)
                else -> it
            }
        } }
        if (amend) nodes = next else commit(next)
    }

    /** Takes away a new branch abandoned before it was named, without leaving a step to undo. */
    fun abandon(id: String) {
        val before = undoStack.lastOrNull() ?: return
        // Another edit, from the web, may have come after the branch was added.
        if (before.none { it.id == id }) nodes = undoStack.removeLast() else delete(id)
    }

    fun setIcon(id: String, icon: String?) =
        commit(keepingLayout(nodes) { list -> list.map { if (it.id == id) it.copy(icon = icon) else it } })

    /** Colours the whole branch, as its lines read as one. */
    fun setColor(id: String, color: Int) {
        val ids = subtree(id)
        commit(nodes.map { if (it.id in ids) it.copy(color = color) else it })
    }

    fun toggle(id: String) =
        commit(keepingLayout(nodes) { list -> list.map { if (it.id == id) it.copy(collapsed = !it.collapsed) else it } })

    fun moveBy(id: String, dx: Float, dy: Float) = edit(id) { it.copy(x = it.x + dx, y = it.y + dy) }

    fun delete(id: String) {
        if (id == root.id) return
        val ids = subtree(id)
        commit(keepingLayout(nodes) { list -> list.filterNot { it.id in ids } })
    }

    fun subtree(id: String): Set<String> {
        val children = childrenByParent()
        val ids = LinkedHashSet<String>()
        fun visit(current: String) {
            if (ids.add(current)) children[current].orEmpty().forEach { visit(it.id) }
        }
        visit(id)
        return ids
    }

    /** Links are not undoable: the task or page exists either way, and undoing would orphan it. */
    fun setLink(id: String, taskId: String?, pageId: String?) {
        fun link(history: List<MapNode>) = keepingLayout(history) { list ->
            list.map { if (it.id == id) it.copy(taskId = taskId, pageId = pageId) else it }
        }
        nodes = link(nodes)
        undoStack.indices.forEach { undoStack[it] = link(undoStack[it]) }
        redoStack.indices.forEach { redoStack[it] = link(redoStack[it]) }
    }

    /** Whether nobody has rearranged the map by hand. */
    val isTidy get() = isTidy(nodes)

    private fun isTidy(list: List<MapNode>) =
        tidied(list).zip(list).all { (a, b) -> abs(a.x - b.x) < .5f && abs(a.y - b.y) < .5f }

    /** Lays the map out again as a balanced two-sided tree. */
    fun tidy() = commit(tidied(nodes))

    /**
     * Applies [edit] to [list]. A map nobody has rearranged by hand is laid out again so it stays balanced;
     * otherwise every branch keeps the place the user gave it.
     */
    private fun keepingLayout(list: List<MapNode>, edit: (List<MapNode>) -> List<MapNode>): List<MapNode> {
        val auto = isTidy(list)
        return edit(list).let { if (auto) tidied(it) else it }
    }

    private fun tidied(list: List<MapNode>): List<MapNode> {
        val root = list.first { it.parentId == null }
        val children = list.filter { it.parentId != null }.sortedBy { it.position }.groupBy { it.parentId }
        val sizes = list.associate { it.id to sizeOf(it) }
        val moved = HashMap<String, Pair<Float, Float>>()
        val heights = HashMap<String, Float>()

        fun height(node: MapNode): Float = heights.getOrPut(node.id) {
            val kids = if (node.collapsed) emptyList() else children[node.id].orEmpty()
            val own = sizes.getValue(node.id).height
            if (kids.isEmpty()) own else maxOf(own, kids.sumOf { height(it).toDouble() }.toFloat() + GAP_Y * (kids.size - 1))
        }

        fun place(parent: MapNode, kids: List<MapNode>, side: Float) {
            var top = -(kids.sumOf { height(it).toDouble() }.toFloat() + GAP_Y * (kids.size - 1)) / 2
            kids.forEach { kid ->
                val dx = side * (sizes.getValue(parent.id).width / 2 + GAP_X + sizes.getValue(kid.id).width / 2)
                moved[kid.id] = dx to top + height(kid) / 2
                top += height(kid) + GAP_Y
                place(kid, children[kid.id].orEmpty(), side)
            }
        }

        val (right, left) = children[root.id].orEmpty().partition { it.x >= 0 }
        place(root, right, 1f)
        place(root, left, -1f)
        return list.map { n -> moved[n.id]?.let { n.copy(x = it.first, y = it.second) } ?: n }
    }
}
